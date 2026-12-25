import AVFoundation
import Foundation
import Listening

// SecondEars FILE.wav [latin|mixed|native]
// What the better second ears write down for one recording, so that the model can be looked at alone. No microphone, no window, and nothing is kept.

func give(_ s: String) -> Never { FileHandle.standardError.write(Data((s + "\n").utf8)); exit(1) }

/// The last half minute of a recording the way the model wants it: one channel, 16000 numbers a second.
func sound(_ file: URL) throws -> [Float] {
    let f = try AVAudioFile(forReading: file), from = f.processingFormat, rate = from.sampleRate, long = Double(Bodhan.longest) + 1
    f.framePosition = max(0, f.length - AVAudioFramePosition(long * rate))
    guard f.length > 0, let all = AVAudioPCMBuffer(pcmFormat: from, frameCapacity: AVAudioFrameCount(f.length - f.framePosition)) else { return [] }
    try f.read(into: all)
    let n = Int(all.frameLength), channels = Int(from.channelCount)
    guard n > 0, let d = all.floatChannelData, let mono = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: rate, channels: 1, interleaved: false), let plain = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: Double(Bodhan.rate), channels: 1, interleaved: false),
          let one = AVAudioPCMBuffer(pcmFormat: mono, frameCapacity: all.frameLength), let to = one.floatChannelData?[0], let change = AVAudioConverter(from: mono, to: plain),
          let out = AVAudioPCMBuffer(pcmFormat: plain, frameCapacity: AVAudioFrameCount(Double(n) * plain.sampleRate / rate) + 1024) else { return [] }
    one.frameLength = all.frameLength
    for i in 0..<n { var sum: Float = 0; for c in 0..<channels { sum += d[c][i * all.stride] }; to[i] = sum / Float(channels) }
    var given = false, trouble: NSError?
    change.convert(to: out, error: &trouble) { _, s in if given { s.pointee = .endOfStream; return nil }; given = true; s.pointee = .haveData; return one }
    if let trouble { throw trouble }
    return out.floatChannelData.map { Array(UnsafeBufferPointer(start: $0[0], count: Int(out.frameLength))) } ?? []
}

let asked = Array(CommandLine.arguments.dropFirst())
guard (1...2).contains(asked.count), let form = Bodhan.Form(rawValue: asked.count > 1 ? asked[1] : "latin") else { give("SecondEars FILE.wav [latin|mixed|native]") }
guard Bodhan.there else { give("The model is not on this Mac. ./get-bodhan fetches it.") }
do {
    let s = try sound(URL(fileURLWithPath: asked[0])), long = String(format: "%.1f", Double(s.count) / Double(Bodhan.rate))
    func ms(_ since: ContinuousClock.Instant) -> Int { Int(since.duration(to: .now) / .milliseconds(1)) }
    var began = ContinuousClock.now
    let ears = try Bodhan(); try ears.warm(); let ready = ms(began)
    began = .now; let heard = try ears.hear(s, form: form), took = ms(began)
    print(heard.text.isEmpty ? "(no words: \(heard.why))" : heard.text)
    print("language \(heard.lang.isEmpty ? "-" : heard.lang), sure \(String(format: "%.2f", heard.sure)), \(took) ms for \(long) s of sound, \(heard.pieces) pieces, model ready after \(ready) ms")
} catch { give(error.localizedDescription) }
