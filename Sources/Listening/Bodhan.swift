import Accelerate
import CoreML
import Foundation

/// The better second ears: Indic-Transcribe Flex by Bodhan AI and AI4Bharat (IIT Madras), one speech model for 27 languages of India, Indian English among them, made for people who mix them in one sentence. In the Core ML form by Muesli.
/// A listener takes the whole piece of sound at once. Then a writer puts down one piece of a word after the other, until it says that this was all.
/// `get-bodhan` fetches the files. How the model wants to be asked was learned from Muesli, see NOTICES.md. Only for one thread at a time.
public final class Bodhan {
    /// latin: everything in English letters, "chrome open maadi". mixed: English words in English letters, the others in their own. native: all in the letters of the language.
    public enum Form: String, Sendable { case latin, mixed, native }
    /// `sure` is how certain the model is of the pieces it wrote, from 0 to 1. Without a text, `why` says what was wrong.
    public struct Heard: Sendable {
        public var lang = "", text = "", sure = 0.0, share = 1.0, pieces = 0, why = ""
        public init(lang: String = "", text: String = "", sure: Double = 0, share: Double = 1, pieces: Int = 0, why: String = "") { self.lang = lang; self.text = text; self.sure = sure; self.share = share; self.pieces = pieces; self.why = why }
    }
    public struct Trouble: LocalizedError { public let errorDescription: String?; init(_ s: String) { errorDescription = s } }
    private struct Words: Decodable { let pieces: [String], special_count: Int, eos_id: Int, prompts: [String: [Int]], mixed_prompts: [String: [Int]]? }

    /// `longest` in seconds. `spoken` are the languages of this house: a short sentence is easily taken for a neighbour of the right one, so the others are not even in the choice.
    public static let rate = 16000, longest = 30, spoken = ["en", "kn", "hi", "te", "ta"]
    public static let folder = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appending(path: "VoyageDive/bodhan")
    public static var there: Bool {
        func has(_ name: String) -> Bool { FileManager.default.fileExists(atPath: folder.appending(path: name).path) }
        return has("frontend.bin") && has("tokenizer.json") && ["encoder", "cross", "decoder"].allSatisfy { has($0 + ".mlpackage") || has($0 + ".mlmodelc") }
    }
    private static let most = 256, seats = 512, never: Float = -10000     // so many pieces are written at most, so many the writer can remember, and this hides one from it
    private let listener: MLModel, bridge: MLModel, writer: MLModel, bands: Bands, words: Words, latin: (off: Int, on: Int)?

    public init(_ folder: URL = Bodhan.folder) throws {
        let words = try JSONDecoder().decode(Words.self, from: Data(contentsOf: folder.appending(path: "tokenizer.json"))); self.words = words
        bands = try Bands(folder.appending(path: "frontend.bin"))
        // units.txt holds one word, gpu, ane, all or cpu. Without it the graphics chip does the work.
        let word = (try? String(contentsOf: folder.appending(path: "units.txt"), encoding: .utf8))?.trimmingCharacters(in: .whitespacesAndNewlines).lowercased() ?? ""
        let units: MLComputeUnits = ["ane": .cpuAndNeuralEngine, "all": .all, "cpu": .cpuOnly][word] ?? .cpuAndGPU
        /// Made ready for this Mac once, which takes a while. The result lies beside the original, so every later start is quick.
        func load(_ name: String) throws -> MLModel {
            let how = MLModelConfiguration(), made = folder.appending(path: name + ".mlmodelc"); how.computeUnits = units
            if name == "encoder" { how.optimizationHints.reshapeFrequency = .infrequent }     // it only ever gets two sizes, see `write`
            if FileManager.default.fileExists(atPath: made.path), let ready = try? MLModel(contentsOf: made, configuration: how) { return ready }
            let new = try MLModel.compileModel(at: folder.appending(path: name + ".mlpackage"))
            try? FileManager.default.removeItem(at: made); try FileManager.default.moveItem(at: new, to: made)
            return try MLModel(contentsOf: made, configuration: how)
        }
        listener = try load("encoder"); bridge = try load("cross"); writer = try load("decoder")
        if let off = words.pieces.firstIndex(of: "<|noromanized|>"), let on = words.pieces.firstIndex(of: "<|romanized|>") { latin = (off, on) } else { latin = nil }
        func takes(_ m: MLModel, _ names: Set<String>) -> Bool { names.isSubset(of: m.modelDescription.inputDescriptionsByName.keys) }
        func fits(_ prompt: [Int]) -> Bool { (4...16).contains(prompt.count) && prompt.allSatisfy(words.pieces.indices.contains) }
        guard takes(listener, ["features", "mask"]), takes(bridge, ["encoder"]), takes(writer, ["ids", "position", "self_mask", "cross_kv", "cross_mask"]), words.pieces.indices.contains(words.eos_id),
              !words.prompts.isEmpty, words.prompts.values.allSatisfy(fits), (words.mixed_prompts ?? [:]).values.allSatisfy(fits) else { throw Trouble("the model of the second ears is another one") }
    }

    /// The very first piece takes longest, so that is a made-up one.
    public func warm() throws { _ = try write((0..<Self.rate).map { sinf(Float($0) / 9) / 99 }, Self.spoken, .latin, least: 2, most: 3) }

    /// The last 30 seconds of this sound as words, in the one language of `langs` and English that fits best. An empty `langs` means all 27.
    public func hear(_ sound: [Float], langs: [String] = Bodhan.spoken, form: Form = .latin) throws -> Heard {
        let s = sound.suffix(Self.longest * Self.rate).map { $0.isFinite ? $0 : 0 }
        guard Self.voice(s) else { return Heard(why: "silence, or only noise") }
        return try write(s, langs, form, least: 0, most: min(Self.most, 24 + s.count / 1000))     // nobody says more than 16 pieces in a second
    }

    /// Whether there may be a voice in it: at least a tenth of a second that stands out from the rest. For silence or an even hum the model would make words up, so it does not get them.
    static func voice(_ s: [Float]) -> Bool {
        let step = rate / 50
        let loud = s.withUnsafeBufferPointer { p in stride(from: 0, through: s.count - step, by: step).map { i in
            var mean: Float = 0, square: Float = 0; vDSP_meanv(p.baseAddress! + i, 1, &mean, vDSP_Length(step)); vDSP_measqv(p.baseAddress! + i, 1, &square, vDSP_Length(step))
            return max(0, square - mean * mean).squareRoot()
        } }.sorted()
        guard loud.count >= 5 else { return false }
        return loud[loud.count - 5] > max(0.002, loud[loud.count / 10] * 2)
    }

    /// A writer that is stuck says the same few pieces again and again: four rounds, and twelve pieces at least. Gives back how many are worth keeping, up to the end of the first round.
    static func stuck(_ a: [Int]) -> Int? {
        for n in 1...16 { let all = max(12, 4 * n); if a.count >= all, (a.count - all..<a.count - n).allSatisfy({ a[$0] == a[$0 + n] }) { return a.count - all + n } }
        return nil
    }

    private static func box<T: MLShapedArrayScalar>(_ v: [T], _ shape: Int...) -> MLFeatureValue { MLFeatureValue(shapedArray: MLShapedArray(scalars: v, shape: shape)) }

    private func write(_ s: [Float], _ langs: [String], _ form: Form, least: Int, most: Int) throws -> Heard {
        // The listener gets a piece of 15 or of 30 seconds, and a mask that says how much of it counts: every new size would cost the graphics chip seconds.
        let (v, frames) = bands.of(s), wide = frames <= 1501 ? 1501 : 3001
        var features = [Float](repeating: 0, count: Bands.count * wide)
        for b in 0..<Bands.count { for f in 0..<frames { features[b * wide + f] = v[b * frames + f] } }
        let mask = (0..<wide).map { Int32($0 < frames ? 1 : 0) }
        let out = try listener.prediction(from: MLDictionaryFeatureProvider(dictionary: ["features": Self.box(features, 1, Bands.count, wide), "mask": Self.box(mask, 1, wide)]))
        guard let heard = out.featureValue(for: "encoder"), let shape = heard.multiArrayValue?.shape, shape.count == 3, let used = out.featureValue(for: "lengths")?.multiArrayValue?[0].intValue,
              let kept = try bridge.prediction(from: MLDictionaryFeatureProvider(dictionary: ["encoder": heard])).featureValue(for: "cross_kv") else { throw Trouble("the second ears heard nothing") }
        let steps = shape[1].intValue, blind = Self.box((0..<steps).map { $0 < used ? 0 : Self.never }, 1, 1, 1, steps)

        /// The writer reads these pieces, the first one at the place `at`, and says for every piece it knows how well it would come next.
        func next(_ ids: [Int], _ at: Int, _ memory: MLState) throws -> [Float] {
            var seen = [Float](repeating: Self.never, count: ids.count * Self.seats)
            for i in ids.indices { for k in 0...at + i { seen[i * Self.seats + k] = 0 } }     // each one sees what stands before it, and itself
            let out = try writer.prediction(from: MLDictionaryFeatureProvider(dictionary: ["ids": Self.box(ids.map(Int32.init), 1, ids.count), "position": Self.box([Int32(at)], 1),
                "self_mask": Self.box(seen, 1, 1, ids.count, Self.seats), "cross_kv": kept, "cross_mask": blind]), using: memory)
            guard let all = out.featureValue(for: "logits")?.multiArrayValue, all.shape.map(\.intValue) == [1, ids.count, words.pieces.count], [.float16, .float32].contains(all.dataType) else { throw Trouble("the second ears wrote nothing") }
            let row = (ids.count - 1) * all.strides[1].intValue, step = all.strides[2].intValue, short = all.dataType == .float16     // only what follows the last piece is of interest
            return all.withUnsafeBytes { raw in words.pieces.indices.map { let i = row + $0 * step; return short ? Float(raw.loadUnaligned(fromByteOffset: i * 2, as: Float16.self)) : raw.loadUnaligned(fromByteOffset: i * 4, as: Float.self) } }
        }

        // Every prompt begins with the same three pieces, and the fourth is the language. So after three of them the writer itself says which language it hears.
        let asked = langs.filter { words.prompts[$0] != nil }, among = asked.isEmpty ? words.prompts.keys.sorted() : (asked + ["en"]).filter { words.prompts[$0] != nil }
        let guess = try next(Array(words.prompts[among[0]]!.prefix(3)), 0, writer.makeState())
        let lang = among.max { guess[words.prompts[$0]![3]] < guess[words.prompts[$1]![3]] }!

        // A mark in the prompt chooses the form. English is written in English letters anyway.
        var ids = words.prompts[lang]!
        if form == .latin, let latin { if lang != "en" { ids = ids.map { $0 == latin.off ? latin.on : $0 } } } else if form != .native { ids = words.mixed_prompts?[lang] ?? ids }

        var said: [Int] = [], logs: [Double] = [], at = 0; let memory = writer.makeState()
        while said.count < most {
            let v = try autoreleasepool { try next(ids, at, memory) }; at += ids.count
            var top: Float = 0, best: vDSP_Length = 0; vDSP_maxvi(v, 1, &top, &best, vDSP_Length(v.count))
            guard top.isFinite else { throw Trouble("the second ears lost count") }
            if Int(best) == words.eos_id, said.count >= least { break }
            var rest: Float = 0; for x in v { rest += expf(x - top) }     // 1 for the best one, and what the others have beside it
            said.append(Int(best)); logs.append(-Double(logf(rest))); ids = [Int(best)]
            if let n = Self.stuck(said) { said.removeSubrange(n...); logs.removeSubrange(n...); break }
        }
        let text = said.filter { $0 >= words.special_count }.map { words.pieces[$0] }.joined().replacingOccurrences(of: "\u{2581}", with: " ").split(whereSeparator: \.isWhitespace).joined(separator: " ")
        let sure = exp(logs.reduce(0, +) / Double(max(1, logs.count)))
        guard text.contains(where: { $0.isLetter || $0.isNumber }) else { return Heard(lang: lang, pieces: said.count, why: "no words in it") }
        guard sure > 0.25 else { return Heard(lang: lang, sure: sure.isFinite ? sure : 0, pieces: said.count, why: "too unsure of: " + text) }     // made up from noise
        return Heard(lang: lang, text: text, sure: sure, pieces: said.count)
    }
}

/// What the listener was trained on: how loud each of 128 bands of the sound is, every hundredth of a second, evened out over the whole piece.
final class Bands {
    static let count = 128
    private static let long = 400, room = 512, hop = 160, bins = 257
    private let window: [Float], bank: [Float], fft: FFTSetup

    init(_ file: URL) throws {
        let raw = try Data(contentsOf: file)
        guard raw.count == (Self.long + Self.count * Self.bins) * 4, let fft = vDSP_create_fftsetup(9, FFTRadix(kFFTRadix2)) else { throw Bodhan.Trouble("the files of the second ears do not fit together") }
        let all = raw.withUnsafeBytes { b in (0..<raw.count / 4).map { b.loadUnaligned(fromByteOffset: $0 * 4, as: Float.self) } }
        window = Array(all[..<Self.long]); bank = Array(all[Self.long...]); self.fft = fft
    }
    deinit { vDSP_destroy_fftsetup(fft) }

    /// Band after band, each with one value per hundredth of a second. Less than a second is put into the middle of a second of silence.
    func of(_ sound: [Float]) -> (values: [Float], frames: Int) {
        let n = Self.room, half = n / 2, side = (n - Self.long) / 2, bins = Self.bins, gap = max(0, Bodhan.rate - sound.count), before = Int((Double(gap) / 2).rounded(.toNearestOrEven))
        let s = gap > 0 ? [Float](repeating: 0, count: before) + sound + [Float](repeating: 0, count: gap - before) : sound, frames = s.count / Self.hop + 1, end = half + s.count - 1
        var x = [Float](repeating: 0, count: s.count + n)
        x[half] = s[0]; for i in 1..<s.count { x[half + i] = s[i] - 0.97 * s[i - 1] }
        for i in 1...half { x[half - i] = x[half + i]; x[end + i] = x[end - i] }     // both ends are mirrored
        var power = [Float](repeating: 0, count: bins * frames), re = [Float](repeating: 0, count: n), im = re
        for f in 0..<frames {
            for i in 0..<n { re[i] = 0; im[i] = 0 }
            for i in 0..<Self.long { re[side + i] = x[f * Self.hop + side + i] * window[i] }
            re.withUnsafeMutableBufferPointer { r in im.withUnsafeMutableBufferPointer { m in
                var z = DSPSplitComplex(realp: r.baseAddress!, imagp: m.baseAddress!); vDSP_fft_zip(fft, &z, 1, 9, FFTDirection(kFFTDirection_Forward))
            } }
            for k in 0..<bins { power[k * frames + f] = re[k] * re[k] + im[k] * im[k] }
        }
        var v = [Float](repeating: 0, count: Self.count * frames)
        vDSP_mmul(bank, 1, power, 1, &v, 1, vDSP_Length(Self.count), vDSP_Length(frames), vDSP_Length(bins))
        for i in v.indices { v[i] = logf(v[i] + 0x1p-24) }
        for b in 0..<Self.count {
            let r = b * frames..<(b + 1) * frames; var sum = 0.0, far = 0.0
            for i in r { sum += Double(v[i]) }
            let mean = sum / Double(frames)
            for i in r { far += (Double(v[i]) - mean) * (Double(v[i]) - mean) }
            let wide = (far / Double(frames - 1)).squareRoot() + 1e-5
            for i in r { v[i] = Float((Double(v[i]) - mean) / wide) }
        }
        return (v, frames)
    }
}
