import AppKit
import AVFoundation
import HandsCore
import Listening
import Speech

/// What can be tuned while it runs. The app itself should never need a rebuild: that would lose the microphone switch.
struct Tune {
    var locale = "en_IN", dictation = true, fast = true
    var quiet = 0.2          // seconds of quiet after which somebody stopped speaking
    var pad = 1.0            // then this much silence goes in at once: the engine works in blocks, and a full block gives the last words now
    var gate = 2.8           // how much louder than the room a voice is
    var least = 0.006        // and at least this loud
    var size = 512           // sound arrives in pieces of this many samples
    var sink = false         // take the sound straight from the microphone's own thread
    var echo = false         // leave out what the Mac itself plays
    var also = true          // keep the last seconds in memory for the second ears
    mutating func take(_ q: [String: Any]) {
        if let v = q["locale"] as? String { locale = v }
        if let v = q["dictation"] as? Bool { dictation = v }
        if let v = q["fast"] as? Bool { fast = v }
        if let v = q["quiet"] as? Double { quiet = v }
        if let v = q["pad"] as? Double { pad = v }
        if let v = q["gate"] as? Double { gate = v }
        if let v = q["least"] as? Double { least = v }
        if let v = q["size"] as? Int { size = min(8192, max(128, v)) }
        if let v = q["sink"] as? Bool { sink = v }
        if let v = q["echo"] as? Bool { echo = v }
        if let v = q["also"] as? Bool { also = v }
    }
}

struct Trouble: LocalizedError { let errorDescription: String?; init(_ s: String) { errorDescription = s } }

/// Turns any sound into what the speech engine wants, and keeps an eye on when somebody speaks.
final class Funnel: @unchecked Sendable {
    let mono: AVAudioFormat, format: AVAudioFormat, change: AVAudioConverter, feed: AsyncStream<AnalyzerInput>.Continuation, tune: Tune
    var say: ([String: Any]) -> Void = { _ in }
    private let plain = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: Tape.rate, channels: 1, interleaved: false)!, thin: AVAudioConverter?, tape: Tape
    private(set) var last = CACurrentMediaTime()
    private var room = 0.01, voice = 0.0, speaking = false, loudest = 0.0, sent = 0.0

    init(rate: Double, format: AVAudioFormat, feed: AsyncStream<AnalyzerInput>.Continuation, tune: Tune, tape: Tape) throws {
        guard rate > 0, let m = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: rate, channels: 1, interleaved: false), let c = AVAudioConverter(from: m, to: format) else { throw Trouble("no microphone") }
        mono = m; change = c; self.format = format; self.feed = feed; self.tune = tune; self.tape = tape; thin = AVAudioConverter(from: m, to: plain); tape.wipe()
    }
    /// Only the first channel counts: with echo removal on, the others are raw microphones.
    func pour(_ samples: UnsafePointer<Float>, _ n: Int, step: Int = 1) {
        guard n > 0, let b = AVAudioPCMBuffer(pcmFormat: mono, frameCapacity: AVAudioFrameCount(n)), let to = b.floatChannelData?[0] else { return }
        b.frameLength = AVAudioFrameCount(n)
        var sum: Float = 0
        for i in 0..<n { let v = samples[i * step]; to[i] = v; sum += v * v }
        guard let out = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(Double(n) * format.sampleRate / mono.sampleRate) + 32) else { return }
        var given = false
        change.convert(to: out, error: nil) { _, s in if given { s.pointee = .noDataNow; return nil }; given = true; s.pointee = .haveData; return b }
        if out.frameLength > 0, case .dropped(let old) = feed.yield(AnalyzerInput(buffer: out)) { tape.lost(Double(old.buffer.frameLength) / format.sampleRate) }
        if tune.also, let thin, let few = AVAudioPCMBuffer(pcmFormat: plain, frameCapacity: AVAudioFrameCount(Double(n) * Tape.rate / mono.sampleRate) + 32) {
            given = false
            thin.convert(to: few, error: nil) { _, s in if given { s.pointee = .noDataNow; return nil }; given = true; s.pointee = .haveData; return b }
            if few.frameLength > 0, let p = few.floatChannelData?[0] { tape.add(p, Int(few.frameLength)) }
        }
        hear(Double((sum / Float(n)).squareRoot()), Double(n) / mono.sampleRate)
    }
    private func hear(_ v: Double, _ seconds: Double) {
        let now = CACurrentMediaTime(); last = now
        room += (v - room) * min(1, seconds * (v < room ? 6 : 0.12))     // the room's own noise: follows down at once, up slowly
        if v > max(tune.least, room * tune.gate) {
            voice = now
            if !speaking { speaking = true; say(["ev": "voice", "on": true, "t": now]) }
        } else if speaking, now - voice > tune.quiet {
            speaking = false; say(["ev": "voice", "on": false, "t": voice])
            if tune.pad > 0, let b = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(tune.pad * format.sampleRate)) {
                b.frameLength = b.frameCapacity
                for p in UnsafeMutableAudioBufferListPointer(b.mutableAudioBufferList) { if let d = p.mData { memset(d, 0, Int(p.mDataByteSize)) } }
                feed.yield(AnalyzerInput(buffer: b)); tape.still(tune.pad)
            }
        }
        loudest = max(loudest * 0.7, v)
        if now - sent > 0.045 { sent = now; say(["ev": "loud", "v": min(1, loudest * 9)]) }
    }
}

/// Jarvis's ears. The microphone is open only while Voyage Dive is connected, everything is turned into words on this Mac,
/// and nothing is stored: the words go down a private line that only this Mac user can open, and are forgotten. The last seconds of sound stay in memory for the second ears, see Tape.
final class Ears: @unchecked Sendable {
    private let lock = NSLock()
    private var peers: [ObjectIdentifier: Peer] = [:], names: [String] = [], tune = Tune()
    private var engine: AVAudioEngine?, funnel: Funnel?, analyzer: SpeechAnalyzer?, busy = false, turn = 0
    private(set) var trouble = ""
    private let tape = Tape()
    private var indic: Indic?
    /// "none" without their files, then "loading", then "ready".
    private(set) var second = "none"
    private let keeper = Keeper()
    /// How the second ears are. When the better ones are on this Mac, the others are not used.
    var others: String { Keeper.there ? keeper.state : second }

    static var allowed: Bool { AVCaptureDevice.authorizationStatus(for: .audio) == .authorized }
    var on: Bool { lock.withLock { analyzer != nil } }

    func tell(_ d: [String: Any]) { for p in lock.withLock({ Array(peers.values) }) { p.send(d) } }

    func add(_ p: Peer) { lock.withLock { peers[ObjectIdentifier(p)] = p }; Task { await self.start() } }
    func remove(_ p: Peer) { if lock.withLock({ peers[ObjectIdentifier(p)] = nil; return peers.isEmpty }) { stop() } }
    func set(_ q: [String: Any]) { lock.withLock { tune.take(q) }; again() }
    /// Names of apps and people that a general speech model would misspell.
    func know(_ n: [String]) { let a = lock.withLock { names = Array(n.prefix(400)); return analyzer }; Task { try? await a?.setContext(self.context()) } }
    private func context() -> AnalysisContext { let c = AnalysisContext(); c.contextualStrings[.general] = lock.withLock { names }; return c }

    /// `file` is for tests: a recording takes the place of the microphone, at the speed it was spoken.
    func start(file: URL? = nil) async {
        guard Self.allowed || file != nil, lock.withLock({ if analyzer != nil || busy || peers.isEmpty { return false }; busy = true; return true }) else { return }
        defer { lock.withLock { busy = false } }
        let tune = lock.withLock { self.tune }
        do {
            let place = Locale(identifier: tune.locale)
            let speech = SpeechTranscriber(locale: place, transcriptionOptions: [], reportingOptions: tune.fast ? [.volatileResults, .fastResults] : [.volatileResults], attributeOptions: [])
            let dictation = DictationTranscriber(locale: place, contentHints: [.shortForm], transcriptionOptions: [], reportingOptions: [.volatileResults, .frequentFinalization], attributeOptions: [])
            let words: any SpeechModule = tune.dictation ? dictation : speech
            if let get = try await AssetInventory.assetInstallationRequest(supporting: [words]) { try await get.downloadAndInstall() }
            guard let format = await SpeechAnalyzer.bestAvailableAudioFormat(compatibleWith: [words]) else { throw Trouble("no speech for \(tune.locale)") }
            let a = SpeechAnalyzer(modules: [words], options: .init(priority: .userInitiated, modelRetention: .processLifetime))
            try await a.setContext(context()); try await a.prepareToAnalyze(in: format)
            let (stream, feed) = AsyncStream<AnalyzerInput>.makeStream(bufferingPolicy: .bufferingNewest(400))
            let id = lock.withLock { turn += 1; return turn }
            func listen() {
                Task { [weak self] in
                    do {
                        if tune.dictation { for try await r in dictation.results { self?.got(r.text, r.isFinal, r.range) } }
                        else { for try await r in speech.results { self?.got(r.text, r.isFinal, r.range) } }
                    } catch { self?.trouble = error.localizedDescription }
                    if file == nil, self?.lock.withLock({ self?.turn == id && self?.analyzer != nil }) == true { self?.again() }
                }
            }
            if let file {
                let f = try AVAudioFile(forReading: file), from = f.processingFormat, funnel = try Funnel(rate: from.sampleRate, format: format, feed: feed, tune: tune, tape: tape)
                funnel.say = { [weak self] in self?.tell($0) }; try await a.start(inputSequence: stream); lock.withLock { analyzer = a; self.funnel = funnel }; listen(); if Keeper.there { wake() }; tell(["ev": "ears", "on": true])
                let step = Int(from.sampleRate / 50); var next = ContinuousClock.now
                guard let all = AVAudioPCMBuffer(pcmFormat: from, frameCapacity: AVAudioFrameCount(f.length)) else { throw Trouble("cannot read it") }
                try f.read(into: all); let n = Int(all.frameLength), quiet = [Float](repeating: 0, count: step)
                for i in stride(from: 0, to: n + step * 65, by: step) {     // 1.3 seconds of quiet follow
                    if i >= n, i < n + step { tell(["ev": "spoken", "t": CACurrentMediaTime()]) }
                    if i + step <= n { funnel.pour(all.floatChannelData![0] + i, step) } else { quiet.withUnsafeBufferPointer { funnel.pour($0.baseAddress!, step) } }
                    next += .milliseconds(20); try await Task.sleep(until: next)
                }
                return stop()
            }
            let e = AVAudioEngine(), mic = e.inputNode
            if tune.echo {
                try mic.setVoiceProcessingEnabled(true)
                mic.voiceProcessingOtherAudioDuckingConfiguration = .init(enableAdvancedDucking: false, duckingLevel: .min)
            }
            let from = mic.outputFormat(forBus: 0), funnel = try Funnel(rate: from.sampleRate, format: format, feed: feed, tune: tune, tape: tape)
            funnel.say = { [weak self] in self?.tell($0) }
            if tune.sink {
                let sink = AVAudioSinkNode { _, frames, list in
                    let b = UnsafeMutableAudioBufferListPointer(UnsafeMutablePointer(mutating: list))
                    if let d = b.first?.mData { funnel.pour(d.assumingMemoryBound(to: Float.self), Int(frames), step: Int(b[0].mNumberChannels)) }
                    return noErr
                }
                e.attach(sink); e.connect(mic, to: sink, format: from)
            } else {
                mic.installTap(onBus: 0, bufferSize: AVAudioFrameCount(tune.size), format: from) { b, _ in if let d = b.floatChannelData { funnel.pour(d[0], Int(b.frameLength), step: b.stride) } }
            }
            e.prepare(); try e.start(); try await a.start(inputSequence: stream)
            lock.withLock { engine = e; analyzer = a; self.funnel = funnel; trouble = "" }; listen(); wake()
            tell(["ev": "ears", "on": true, "rate": from.sampleRate, "channels": Int(from.channelCount)])
        } catch { trouble = error.localizedDescription; tell(["ev": "ears", "on": false, "why": trouble]) }
    }
    /// The second ears are loaded beside the first, which hear at once. The very first time the Neural Engine needs some seconds to get ready for them.
    private func wake() {
        if Keeper.there { if lock.withLock({ tune.also }) { keeper.open() }; return }
        guard Indic.there, lock.withLock({ if tune.also, indic == nil, second != "loading" { second = "loading"; return true }; return false }) else { return }
        Task.detached(priority: .utility) { [self] in
            do {
                let new = try await Indic(); _ = try new.hear([Float](repeating: 0.001, count: Int(Tape.rate)), [])     // the first piece takes longest
                lock.withLock { indic = new; second = "ready" }
            } catch { lock.withLock { second = error.localizedDescription }; NSLog("Jarvis, second ears: \(error.localizedDescription)") }
        }
    }
    /// What was said between two moments, on the clock of the words, in the languages that the first ears do not know. The surest comes first.
    func also(_ q: [String: Any]) -> [String: Any] {
        let (it, state) = lock.withLock { (indic, second) }, now = CACurrentMediaTime(), better = Keeper.there
        if !better, it == nil { return ["error": "FAILED", "why": state == "none" ? "there are no second ears on this Mac" : state] }
        guard let from = q["from"] as? Double, let to = q["to"] as? Double else { return ["error": "FAILED", "why": "from when to when?"] }
        guard !better, let it else { return keeper.also(tape.cut(from, to, most: 18), q) }     // the tape forgets after 20 seconds, and the question comes a little late
        do {
            let all = try it.hear(tape.cut(from, to, most: it.longest), q["langs"] as? [String] ?? ["kn", "te", "hi", "ta"]).sorted { $0.sure > $1.sure }
            return ["ok": true, "ms": Int((CACurrentMediaTime() - now) * 1000), "texts": all.map { ["lang": $0.lang, "text": $0.text, "sure": $0.sure, "share": $0.share] as [String: Any] }]
        } catch { return ["error": "FAILED", "why": error.localizedDescription] }
    }
    private func got(_ text: AttributedString, _ final: Bool, _ range: CMTimeRange) {
        tell(["ev": "words", "text": String(text.characters), "final": final, "from": range.start.seconds, "to": range.end.seconds, "t": CACurrentMediaTime()])
    }
    func stop() {
        let (e, f, a) = lock.withLock { let r = (engine, funnel, analyzer); engine = nil; funnel = nil; analyzer = nil; return r }
        if let e { if !tuneSink(e) { e.inputNode.removeTap(onBus: 0) }; e.stop() }
        tape.wipe(); keeper.close(); f?.feed.finish(); if let a { Task { await a.cancelAndFinishNow() }; tell(["ev": "ears", "on": false]) }
    }
    private func tuneSink(_ e: AVAudioEngine) -> Bool { e.attachedNodes.contains { $0 is AVAudioSinkNode } }
    /// New settings, another microphone, or a call that changed the sound: start over.
    func again() { guard on else { return }; stop(); Task { try? await Task.sleep(for: .milliseconds(300)); await start() } }
    /// The engine stops by itself when the microphone changes, and says nothing when a wireless one disappears.
    func check() {
        let (e, f) = lock.withLock { (engine, funnel) }
        if let e, let f, !e.isRunning || CACurrentMediaTime() - f.last > 3 { again() }
        else if e == nil, !on { Task { await start() } }
    }
}

let ears = Ears()

@MainActor final class App: NSObject, NSApplicationDelegate {
    private var line: Line?, pulse: Timer?
    func applicationDidFinishLaunching(_: Notification) {
        if let id = Bundle.main.bundleIdentifier, NSRunningApplication.runningApplications(withBundleIdentifier: id).count > 1 { return NSApp.terminate(nil) }
        let line = Line("jarvis.sock") { p in
            while let q = p.next() {
                switch q["op"] as? String {
                case "hello": p.send(["ok": true, "mic": Ears.allowed, "asked": AVCaptureDevice.authorizationStatus(for: .audio) != .notDetermined, "on": ears.on, "trouble": ears.trouble, "also": ears.others])
                case "ask":
                    DispatchQueue.main.async { NSApp.activate() }
                    AVCaptureDevice.requestAccess(for: .audio) { yes in p.send(["ok": true, "mic": yes]); if yes { Task { await ears.start() } } }
                case "names": ears.know(q["names"] as? [String] ?? []); p.send(["ok": true])
                case "also": p.send(ears.also(q))
                case "tune": ears.set(q); p.send(["ok": true])
                case "listen": p.send(["ok": true]); ears.add(p); while p.next() != nil {}; ears.remove(p); return
                case "hear": if let f = q["file"] as? String { ears.stop(); Task { try? await Task.sleep(for: .milliseconds(200)); await ears.start(file: URL(fileURLWithPath: f)) } }; p.send(["ok": true])
                case "quit": p.send(["ok": true]); DispatchQueue.main.async { NSApp.terminate(nil) }
                default: p.send(["error": "FAILED", "why": "I do not know that request"])
                }
            }
        }
        do { try line.start(); self.line = line } catch { NSLog("Jarvis: \(error.localizedDescription)") }
        pulse = Timer.scheduledTimer(withTimeInterval: 1.5, repeats: true) { _ in ears.check() }
    }
}

MainActor.assumeIsolated {
    let app = App()
    NSApplication.shared.delegate = app
    NSApplication.shared.setActivationPolicy(.accessory)
    withExtendedLifetime(app) { NSApplication.shared.run() }
}
