import Accelerate
import CoreML
import Foundation

/// The last seconds of sound, only in memory. They are wiped when the microphone closes, and nothing but words ever leaves this app.
/// Moments are those of the words: they count what the speech engine gets, with the silence that is put in after each voice.
final class Tape: @unchecked Sendable {
    static let rate = 16000.0
    private let lock = NSLock(), size = Int(Tape.rate) * 20
    private var ring: [Float], count = 0, gone = 0.0, pads: [(at: Double, long: Double)] = []
    init() { ring = [Float](repeating: 0, count: size) }

    func add(_ p: UnsafePointer<Float>, _ n: Int) { lock.withLock { for i in 0..<n { ring[(count + i) % size] = p[i] }; count += n } }
    /// Silence that only the engine gets: time on its clock, but no place in here.
    func still(_ long: Double) { lock.withLock { pads.append((Double(count) / Self.rate + gone + pads.reduce(0) { $0 + $1.long }, long)); if pads.count > 80 { gone += pads.removeFirst().long } } }
    /// Sound that the engine never got, because it could not keep up.
    func lost(_ long: Double) { lock.withLock { gone -= long } }
    func wipe() { lock.withLock { ring = [Float](repeating: 0, count: size); count = 0; gone = 0; pads = [] } }
    /// What was heard between two moments, at most the last `most` seconds of it. Nothing when its beginning is forgotten already.
    func cut(_ from: Double, _ to: Double, most: Double) -> [Float] {
        lock.withLock {
            func place(_ t: Double) -> Int { Int((t - gone - pads.reduce(0) { $0 + min($1.long, max(0, t - $1.at)) }) * Self.rate) }
            let last = min(count, place(to)), first = max(0, place(from), last - Int(most * Self.rate))
            return first >= count - size && first < last ? (first..<last).map { ring[$0 % size] } : []
        }
    }
}

/// The second ears, for what the first ones cannot hear: IndicConformer by AI4Bharat (MIT), one speech model for 22 languages of India, in the Core ML form by harikanth (MIT).
/// It runs on the Neural Engine, so films and renders keep the graphics chip. The files lie in Application Support, and without them there are simply no second ears.
/// Each language has its own columns in what the model says: its pieces of words, and at the end a blank.
final class Indic: @unchecked Sendable {
    struct Heard { let lang: String, text: String, sure: Double, share: Double }
    private struct Shape: Decodable { let sample_rate, n_fft, hop_length, win_length, n_mels: Int, preemphasis, log_zero_guard, normalize_guard: Float }
    private struct Info: Decodable { let num_classes: Int }
    private let model: MLModel, shape: Shape, window: [Float], bank: [Float], pieces: [String: [String]], columns: [String: [Int]], fft: FFTSetup, wide: Int, steps: Int, lock = NSLock()

    static let folder = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appending(path: "VoyageDive/indic")
    static let name = "IndicConformerCTC-pal8.mlmodelc"
    static var there: Bool { FileManager.default.fileExists(atPath: folder.appending(path: name).path) }

    init() async throws {
        func read<T: Decodable>(_ file: String) throws -> T { try JSONDecoder().decode(T.self, from: Data(contentsOf: Self.folder.appending(path: file))) }
        let shape: Shape = try read("preprocessor.json"), info: Info = try read("assets.json"), bins = shape.n_fft / 2 + 1
        let pieces: [String: [String]] = try read("vocab.json"), columns: [String: [Int]] = try read("language_columns.json")
        self.pieces = pieces; self.columns = columns; self.shape = shape
        let raw = try Data(contentsOf: Self.folder.appending(path: "preprocessor.bin")), all = raw.withUnsafeBytes { b in (0..<raw.count / 4).map { b.loadUnaligned(fromByteOffset: $0 * 4, as: Float.self) } }
        guard shape.sample_rate == Int(Tape.rate), shape.n_fft.nonzeroBitCount == 1, (1...shape.n_fft).contains(shape.win_length), shape.hop_length > 0, all.count == shape.win_length + shape.n_mels * bins,
              let fft = vDSP_create_fftsetup(vDSP_Length(shape.n_fft.trailingZeroBitCount), FFTRadix(kFFTRadix2)) else { throw Trouble("the files of the second ears do not fit together") }
        window = Array(all[..<shape.win_length]); bank = Array(all[shape.win_length...]); self.fft = fft
        let how = MLModelConfiguration(); how.computeUnits = .cpuAndNeuralEngine
        model = try await MLModel.load(contentsOf: Self.folder.appending(path: Self.name), configuration: how)
        let into = model.modelDescription.inputDescriptionsByName["mel"]?.multiArrayConstraint?.shape.map(\.intValue) ?? [], out = model.modelDescription.outputDescriptionsByName["logits"]?.multiArrayConstraint?.shape.map(\.intValue) ?? []
        guard into.count == 3, into[1] == shape.n_mels, out.count == 3, out[2] == info.num_classes, columns.allSatisfy({ k, c in c.count == (pieces[k]?.count ?? -9) + 1 && c.allSatisfy { (0..<info.num_classes).contains($0) } }) else { throw Trouble("the model of the second ears is another one") }
        wide = into[2]; steps = out[1]
    }
    deinit { vDSP_destroy_fftsetup(fft) }

    /// The longest piece that goes in at once, in seconds.
    var longest: Double { Double(wide - 1) * Double(shape.hop_length) / Tape.rate }

    /// What the model was trained on: how loud each of 80 bands is, every 10 ms, evened out over the whole piece.
    private func bands(_ s: [Float]) -> (values: [Float], frames: Int) {
        let n = shape.n_fft, half = n / 2, bins = half + 1, hop = shape.hop_length, frames = s.count / hop + 1, side = (n - shape.win_length) / 2, mels = shape.n_mels, end = half + s.count - 1
        var x = [Float](repeating: 0, count: s.count + n)
        x[half] = s[0]; for i in 1..<s.count { x[half + i] = s[i] - shape.preemphasis * s[i - 1] }
        for i in 1...half { x[half - i] = x[half + i]; x[end + i] = x[end - i] }     // both ends are mirrored
        var power = [Float](repeating: 0, count: frames * bins), piece = [Float](repeating: 0, count: n), re = [Float](repeating: 0, count: half), im = re
        for f in 0..<frames {
            for i in 0..<shape.win_length { piece[side + i] = x[f * hop + side + i] * window[i] }
            re.withUnsafeMutableBufferPointer { r in
                im.withUnsafeMutableBufferPointer { m in
                    var z = DSPSplitComplex(realp: r.baseAddress!, imagp: m.baseAddress!)
                    piece.withUnsafeBytes { vDSP_ctoz($0.bindMemory(to: DSPComplex.self).baseAddress!, 2, &z, 1, vDSP_Length(half)) }
                    vDSP_fft_zrip(fft, &z, 1, vDSP_Length(n.trailingZeroBitCount), FFTDirection(kFFTDirection_Forward))
                }
            }
            // It gives twice the usual numbers, and the lowest and the highest note share the first place.
            let row = f * bins
            power[row] = re[0] * re[0] / 4; power[row + half] = im[0] * im[0] / 4
            for k in 1..<half { power[row + k] = (re[k] * re[k] + im[k] * im[k]) / 4 }
        }
        var turned = [Float](repeating: 0, count: power.count), v = [Float](repeating: 0, count: mels * frames)
        vDSP_mtrans(power, 1, &turned, 1, vDSP_Length(bins), vDSP_Length(frames))
        vDSP_mmul(bank, 1, turned, 1, &v, 1, vDSP_Length(mels), vDSP_Length(frames), vDSP_Length(bins))
        for i in v.indices { v[i] = logf(v[i] + shape.log_zero_guard) }
        for m in 0..<mels {
            let r = m * frames..<(m + 1) * frames; var sum = 0.0, far = 0.0
            for i in r { sum += Double(v[i]) }
            let mean = sum / Double(frames)
            for i in r { far += (Double(v[i]) - mean) * (Double(v[i]) - mean) }
            let wide = (far / Double(max(1, frames - 1))).squareRoot() + Double(shape.normalize_guard)
            for i in r { v[i] = Float((Double(v[i]) - mean) / wide) }
        }
        return (v, frames)
    }

    /// The same sound as words of each of these languages. `sure` is how certain the model is of the pieces it wrote, from 0 to 1: the language that was really spoken has the highest.
    func hear(_ sound: [Float], _ langs: [String]) throws -> [Heard] {
        guard sound.count > shape.n_fft else { return [] }
        let (v, all) = bands(sound), frames = min(all, wide), mels = shape.n_mels
        let mel = try MLMultiArray(shape: [1, mels, wide] as [NSNumber], dataType: .float32), length = try MLMultiArray(shape: [1], dataType: .int32)
        mel.withUnsafeMutableBytes { raw, by in
            let p = raw.bindMemory(to: Float.self); p.update(repeating: 0)
            for m in 0..<mels { for f in 0..<frames { p[m * by[1] + f * by[2]] = v[m * all + f] } }
        }
        length[0] = NSNumber(value: frames)
        let out = try lock.withLock { try model.prediction(from: MLDictionaryFeatureProvider(dictionary: ["mel": mel, "length": length])) }
        guard let logits = out.featureValue(for: "logits")?.multiArrayValue, [.float16, .float32].contains(logits.dataType) else { throw Trouble("the second ears said nothing") }
        let used = min(steps, (frames + 7) / 8), row = logits.strides[1].intValue, step = logits.strides[2].intValue, short = logits.dataType == .float16
        return logits.withUnsafeBytes { raw in
            func at(_ t: Int, _ c: Int) -> Float { let i = t * row + c * step; return short ? Float(raw.loadUnaligned(fromByteOffset: i * 2, as: Float16.self)) : raw.loadUnaligned(fromByteOffset: i * 4, as: Float.self) }
            return langs.compactMap { lang in
                guard let cols = columns[lang], let names = pieces[lang] else { return nil }
                var text = "", before = names.count, sum = 0.0, said = 0, now = [Float](repeating: 0, count: cols.count)
                for t in 0..<used {
                    var best = 0
                    for (j, c) in cols.enumerated() { now[j] = at(t, c); if now[j] > now[best] { best = j } }
                    if best < names.count {
                        var rest: Float = 0; for x in now { rest += expf(x - now[best]) }
                        sum -= Double(logf(rest)); said += 1
                        if best != before { text += names[best] }     // the same piece right after itself is one long sound
                    }
                    before = best
                }
                let words = text.replacingOccurrences(of: "\u{2581}", with: " ").trimmingCharacters(in: .whitespaces)
                return words.isEmpty ? nil : Heard(lang: lang, text: words, sure: exp(sum / Double(said)), share: Double(said) / Double(max(1, used)))
            }
        }
    }
}
