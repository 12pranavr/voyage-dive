import Foundation
import Listening

/// The small second ears, which know Kannada: the program JarvisWords inside this app, see Sources/Words. It gets the sound through a pipe and gives words back. Only for one thread at a time.
/// `get-kannada` fetches its three files. It writes English words by their sound as well, so its line never stands alone, only below the one of the first ears.
final class Tiny: Second {
    static let folder = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appending(path: "VoyageDive/kannada")
    private static let program = Bundle.main.bundleURL.appending(path: "Contents/MacOS/JarvisWords")
    static var there: Bool { FileManager.default.isExecutableFile(atPath: program.path) && ["tinyasr.wasm", "ta-te-kn-ml.tzf", "silero_vad.onnx"].allSatisfy { FileManager.default.fileExists(atPath: folder.appending(path: $0).path) } }
    private let p = Process(), to = Pipe(), from = Pipe()
    private var rest = Data()

    init() throws {
        p.executableURL = Self.program; p.arguments = [Self.folder.path]; p.environment = [:]; p.standardInput = to; p.standardOutput = from; p.standardError = FileHandle.nullDevice; p.qualityOfService = .userInitiated
        _ = fcntl(to.fileHandleForWriting.fileDescriptor, F_SETNOSIGPIPE, 1)     // when it is gone, a write fails and does not take the ears along
        try p.run()
    }
    deinit { end() }
    func end() { try? to.fileHandleForWriting.close(); if p.isRunning { p.terminate() } }

    /// It says a word when the model is loaded.
    func warm() throws { try within(20) { if try next()["ready"] == nil { throw Trouble("the Kannada ears did not start") } } }
    func hear(_ sound: [Float], langs: [String], form: Bodhan.Form) throws -> Bodhan.Heard {
        guard !sound.isEmpty else { return Bodhan.Heard(why: "no sound") }
        return try within(6) {
            var n = UInt32(sound.count); try to.fileHandleForWriting.write(contentsOf: Data(bytes: &n, count: 4) + sound.withUnsafeBytes { Data($0) })
            let text = (try next()["text"] as? String ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
            return Bodhan.Heard(lang: "kn", text: text, sure: -1, why: text.isEmpty ? "silence, or only noise" : "")     // it does not say how sure it is
        }
    }
    /// One that hangs is ended, and then the read or the write that waits for it fails.
    private func within<T>(_ seconds: Double, _ work: () throws -> T) throws -> T {
        let late = DispatchWorkItem { [p] in if p.isRunning { kill(p.processIdentifier, SIGKILL) } }
        DispatchQueue.global(qos: .userInitiated).asyncAfter(deadline: .now() + seconds, execute: late); defer { late.cancel() }
        do { return try work() } catch { end(); throw error }
    }
    private func next() throws -> [String: Any] {
        while true {
            if let i = rest.firstIndex(of: 10) {
                let line = rest[rest.startIndex..<i]; rest = Data(rest[(i + 1)...])
                guard let d = try? JSONSerialization.jsonObject(with: line) as? [String: Any] else { throw Trouble("the Kannada ears said something odd") }
                if let why = d["why"] as? String { throw Trouble(why) }
                return d
            }
            let more = from.fileHandleForReading.availableData
            if more.isEmpty { throw Trouble("the Kannada ears are gone") }
            rest += more
        }
    }
}
