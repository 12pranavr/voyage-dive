import AppKit
import AudioToolbox
import AVFoundation
import CoreAudio
import HandsCore
import Speech

/// What can be tuned while it runs. The app itself should never need a rebuild: that would lose its switch in the settings of macOS.
struct Tune {
    var apps: [String] = []          // whose sound: how the name begins that macOS gives a program ("com.google.Chrome"), or a piece of its path ("/zoom.us.app/"). None: everything this Mac plays
    var not: [String] = []           // and whose sound never, when it is everything
    var ways = ["apps", "apps clock", "apps clock wait", "all", "all clock"]     // see Tap. The next one is tried when one gives nothing
    var first = 4.0                  // so many seconds a way may stay without a single piece of sound, while the program plays
    var mute = 0.0                   // and so many with nothing but silence in it. 0: silence is no reason
    var locale = "en_IN", talk = true     // the engine for long talks, which gives whole sentences, or the one for dictation
    var fast = true                  // words up to two seconds earlier, and now and then a wrong one more
    var quiet = 0.35                 // seconds of quiet after which somebody stopped speaking
    var pad = 1.0                    // then this much silence goes in at once: the engine works in blocks, and a full block gives the last words now
    var gate = 2.5                   // how much louder than the rest a voice is
    var least = 0.002                // and at least this loud
    var patience = 20.0              // so many seconds macOS may take to let go of the sound
    mutating func take(_ q: [String: Any]) {
        if let v = q["apps"] as? [String] { apps = v }
        if let v = q["not"] as? [String] { not = v }
        if let v = q["ways"] as? [String], !v.isEmpty { ways = v }
        if let v = q["first"] as? Double { first = max(1, v) }
        if let v = q["mute"] as? Double { mute = v }
        if let v = q["locale"] as? String { locale = v }
        if let v = q["talk"] as? Bool { talk = v }
        if let v = q["fast"] as? Bool { fast = v }
        if let v = q["quiet"] as? Double { quiet = v }
        if let v = q["pad"] as? Double { pad = v }
        if let v = q["gate"] as? Double { gate = v }
        if let v = q["least"] as? Double { least = v }
        if let v = q["patience"] as? Double { patience = min(30, max(3, v)) }
    }
}

struct Trouble: LocalizedError { let errorDescription: String?; init(_ s: String) { errorDescription = s } }
func check(_ e: OSStatus, _ what: String) throws { if e != noErr { throw Trouble("\(what) (\(e))") } }
func epoch() -> Double { Date().timeIntervalSince1970 }

// MARK: - The leave of its owner

/// macOS has no public way for an app to ask whether it may hear what the Mac plays. These two functions of its own privacy service only read the answer for this app, and bring up macOS's own question. Nothing can be switched on with them.
enum Leave {
    private typealias Look = @convention(c) (CFString, CFDictionary?) -> Int
    private typealias Ask = @convention(c) (CFString, CFDictionary?, @escaping (Bool) -> Void) -> Void
    private static let service = "kTCCServiceAudioCapture" as CFString
    private static let from = dlopen("/System/Library/PrivateFrameworks/TCC.framework/Versions/A/TCC", RTLD_NOW)
    private static func find<T>(_ name: String, _: T.Type) -> T? { from.flatMap { dlsym($0, name) }.map { unsafeBitCast($0, to: T.self) } }

    static var state: String { find("TCCAccessPreflight", Look.self).map { [0: "yes", 1: "no"][$0(service, nil)] ?? "not asked" } ?? "unknown" }
    static func ask(_ done: @escaping (Bool) -> Void) { if let f = find("TCCAccessRequest", Ask.self) { f(service, nil, done) } else { done(false) } }
}

/// What the other side of a call says is only for the Jarvis that its own starter runs. macOS gave the leave for the sound to this app, and no other program should get those words without a leave of its own.
/// The signature of that starter is sealed into this app when it is built. Others may play a recording into it and read that, for tests.
enum Owner {
    private static let need = Bundle.main.object(forInfoDictionaryKey: "JarvisStart") as? String
    static func knows(_ pid: pid_t) -> Bool {
        var i = proc_bsdinfo(), code: SecCode?, rule: SecRequirement?; let size = Int32(MemoryLayout<proc_bsdinfo>.size)
        guard let need, pid > 1, proc_pidinfo(pid, PROC_PIDTBSDINFO, 0, &i, size) == size, i.pbi_ppid > 1,
              SecRequirementCreateWithString(need as CFString, [], &rule) == errSecSuccess, let rule,
              SecCodeCopyGuestWithAttributes(nil, [kSecGuestAttributePid: Int(i.pbi_ppid)] as CFDictionary, [], &code) == errSecSuccess, let code else { return false }
        return SecCodeCheckValidity(code, [], rule) == errSecSuccess
    }
}

// MARK: - The programs that play something

func place(_ s: AudioObjectPropertySelector, _ scope: AudioObjectPropertyScope = kAudioObjectPropertyScopeGlobal) -> AudioObjectPropertyAddress { .init(mSelector: s, mScope: scope, mElement: kAudioObjectPropertyElementMain) }
func number(_ o: AudioObjectID, _ s: AudioObjectPropertySelector) -> UInt32 { var a = place(s), v: UInt32 = 0, n = UInt32(4); return AudioObjectGetPropertyData(o, &a, 0, nil, &n, &v) == noErr ? v : 0 }
func words(_ o: AudioObjectID, _ s: AudioObjectPropertySelector) -> String {
    var a = place(s), v: Unmanaged<CFString>?, n = UInt32(MemoryLayout<Unmanaged<CFString>?>.size)
    return AudioObjectGetPropertyData(o, &a, 0, nil, &n, &v) == noErr ? (v?.takeRetainedValue() as String?) ?? "" : ""
}
func many(_ o: AudioObjectID, _ s: AudioObjectPropertySelector, _ scope: AudioObjectPropertyScope = kAudioObjectPropertyScopeGlobal) -> [AudioObjectID] {
    var a = place(s, scope), n = UInt32(0)
    guard AudioObjectGetPropertyDataSize(o, &a, 0, nil, &n) == noErr, n >= 4 else { return [] }
    var all = [AudioObjectID](repeating: 0, count: Int(n) / 4)
    return AudioObjectGetPropertyData(o, &a, 0, nil, &n, &all) == noErr ? Array(all.prefix(Int(n) / 4)) : []
}
let system = AudioObjectID(kAudioObjectSystemObject)

struct Program {
    let id: AudioObjectID, name: String, path: String
    var plays: Bool { number(id, kAudioProcessPropertyIsRunningOutput) != 0 }
    /// All that macOS knows with sound, without this one. Reading that list needs no leave.
    static func all() -> [Program] {
        many(system, kAudioHardwarePropertyProcessObjectList).compactMap { id in
            let pid = pid_t(bitPattern: number(id, kAudioProcessPropertyPID)); guard pid != getpid() else { return nil }
            var b = [CChar](repeating: 0, count: 4096); let n = proc_pidpath(pid, &b, UInt32(b.count))
            return Program(id: id, name: words(id, kAudioProcessPropertyBundleID), path: n > 0 ? String(cString: b) : "")
        }
    }
    func fits(_ names: [String]) -> Bool { names.contains { $0.hasPrefix("/") ? path.contains($0) : !$0.isEmpty && name.hasPrefix($0) } }
}

/// Reads along what programs play. They go on to the loudspeakers or headphones as always. The sound comes from inside the Mac, before the volume, so headphones and a quiet Mac make no difference.
/// A way is some words: "apps" only the chosen programs, "all" everything without the unwanted ones. "wait" begins with the first sound of them. "clock" takes the output device as the clock, which some need.
final class Tap: @unchecked Sendable {
    let way: String, device: AudioObjectID, born = CACurrentMediaTime()
    private(set) var rate = 0.0
    private var tap = AudioObjectID(kAudioObjectUnknown), box = AudioObjectID(kAudioObjectUnknown), run: AudioDeviceIOProcID?
    static let queue = DispatchQueue(label: "calls.sound", qos: .userInteractive)     // one for all of them, so that nothing comes from two sides at once. Never stop one from here: macOS would wait for itself
    static var patience = 20.0
    private final class Flag: @unchecked Sendable { var off = false }
    private let flag = Flag()
    static var output: AudioObjectID { number(system, kAudioHardwarePropertyDefaultOutputDevice) }

    init(_ way: String) { self.way = way; device = Tap.output }

    /// `got` gets the samples, how many for each channel, how many channels and how many samples a second. `failed` comes later, from another thread.
    func start(_ ids: [AudioObjectID], not: [AudioObjectID], got: @escaping (UnsafePointer<Float>, Int, Int, Double) -> Void, failed: @escaping (String) -> Void) throws {
        let d = way.contains("stereo") ? (way.hasPrefix("all") ? CATapDescription(stereoGlobalTapButExcludeProcesses: not) : CATapDescription(stereoMixdownOfProcesses: ids)) : way.hasPrefix("all") ? CATapDescription(monoGlobalTapButExcludeProcesses: not) : CATapDescription(monoMixdownOfProcesses: ids), id = UUID()
        d.name = "Jarvis Calls"; d.uuid = id; d.isPrivate = true; d.muteBehavior = .unmuted
        try check(AudioHardwareCreateProcessTap(d, &tap), "macOS gives me none of that sound")
        guard let f = shape(), f.mFormatID == kAudioFormatLinearPCM, f.mFormatFlags & kAudioFormatFlagIsFloat != 0, f.mBitsPerChannel == 32, f.mSampleRate > 0 else { throw Trouble("that sound has a form I do not know") }
        let rate = f.mSampleRate; self.rate = rate
        var what: [String: Any] = [kAudioAggregateDeviceNameKey: "Jarvis Calls", kAudioAggregateDeviceUIDKey: "in.voyage.calls." + UUID().uuidString, kAudioAggregateDeviceIsPrivateKey: true, kAudioAggregateDeviceIsStackedKey: false,
                                   kAudioAggregateDeviceTapAutoStartKey: way.contains("wait"), kAudioAggregateDeviceTapListKey: [[kAudioSubTapUIDKey: id.uuidString, kAudioSubTapDriftCompensationKey: !way.contains("free")]]]
        if way.contains("clock") {
            let uid = words(device, kAudioDevicePropertyDeviceUID)
            guard !uid.isEmpty, many(device, kAudioDevicePropertyStreams, kAudioObjectPropertyScopeInput).isEmpty else { throw Trouble("this output has a microphone in it, and that is not for me") }
            what[kAudioAggregateDeviceMainSubDeviceKey] = uid; what[kAudioAggregateDeviceSubDeviceListKey] = [[kAudioSubDeviceUIDKey: uid]]
        }
        try check(AudioHardwareCreateAggregateDevice(what as CFDictionary, &box), "macOS cannot connect that sound")
        try check(AudioDeviceCreateIOProcIDWithBlock(&run, box, Tap.queue) { [flag] _, input, _, _, _ in
            // The last one is that of the tap. An output device without a microphone has none of its own.
            guard !flag.off, let b = UnsafeMutableAudioBufferListPointer(UnsafeMutablePointer(mutating: input)).last, let p = b.mData, b.mNumberChannels > 0 else { return }
            let n = Int(b.mDataByteSize) / 4 / Int(b.mNumberChannels); if n > 0 { got(p.assumingMemoryBound(to: Float.self), n, Int(b.mNumberChannels), rate) }
        }, "macOS cannot read that sound")
        // With "wait" macOS may keep this call until the first sound comes. So it has a thread of its own, and nobody waits with it.
        let (box, run) = (self.box, self.run); Thread.detachNewThread { let e = AudioDeviceStart(box, run); if e != noErr { failed("macOS does not start that sound (\(e))") } }
    }
    private func shape() -> AudioStreamBasicDescription? { var a = place(kAudioTapPropertyFormat), f = AudioStreamBasicDescription(), n = UInt32(MemoryLayout<AudioStreamBasicDescription>.size); return AudioObjectGetPropertyData(tap, &a, 0, nil, &n, &f) == noErr ? f : nil }
    /// Other headphones, or the same ones in the middle of a call, change the form of the sound. Then a new one is needed.
    var old: Bool { Tap.output != device || shape()?.mSampleRate != rate }

    /// After this nothing is heard any more, whatever happens: when macOS does not let go of the sound within three seconds, the whole app ends, and with it everything it had open.
    func stop(_ limit: Double = 3) {
        let (tap, box, run) = (self.tap, self.box, self.run), done = DispatchSemaphore(value: 0)
        self.run = nil; self.box = AudioObjectID(kAudioObjectUnknown); self.tap = AudioObjectID(kAudioObjectUnknown)
        guard tap != kAudioObjectUnknown || box != kAudioObjectUnknown else { return }
        Tap.queue.async { [flag] in flag.off = true }
        Thread.detachNewThread {
            if box != kAudioObjectUnknown {
                if let run { AudioDeviceStop(box, run); AudioDeviceDestroyIOProcID(box, run) }
                AudioHardwareDestroyAggregateDevice(box)
            }
            if tap != kAudioObjectUnknown { AudioHardwareDestroyProcessTap(tap) }
            done.signal()
        }
        DispatchQueue.global().asyncAfter(deadline: .now() + limit) { if done.wait(timeout: .now()) == .timedOut { NSLog("Jarvis Calls: macOS did not let go of the sound, so I end myself"); _exit(1) } }
    }
}

// MARK: - From sound to words

/// Turns that sound into what the speech engine wants, and keeps an eye on when somebody speaks. Everything here happens on Tap.queue.
final class Funnel: @unchecked Sendable {
    let format: AVAudioFormat, feed: AsyncStream<AnalyzerInput>.Continuation, live: Bool
    var tune: Tune, say: ([String: Any]) -> Void = { _ in }
    private var mono: AVAudioFormat?, change: AVAudioConverter?
    private(set) var last = 0.0, sound = 0.0, heard = 0.0, loudest = 0.0     // when something came, when it was more than silence, how many seconds of that there were, and how loud it was since somebody asked
    private var room = 0.004, voice = 0.0, speaking = false
    private var fed = 0.0, marks: [(Double, Double)] = []; private let lock = NSLock()     // how much the engine has got, and when that was
    private(set) var lost = 0.0; var spoken = 0.0
    var pace: Double { right }
    private var since = 0.0, frames = 0, told = 0.0, right = 0.0, maybe = 0.0

    init(format: AVAudioFormat, feed: AsyncStream<AnalyzerInput>.Continuation, tune: Tune, live: Bool) { self.format = format; self.feed = feed; self.tune = tune; self.live = live }

    /// The time of day at this place in the engine's own time, which has extra silence in it.
    func when(_ t: Double) -> Double { lock.withLock { guard let i = marks.firstIndex(where: { $0.0 >= t }) else { return marks.last?.1 ?? epoch() }; let at = marks[i].1 - (marks[i].0 - t); return i > 0 ? max(marks[i - 1].1, at) : at } }

    private func give(_ b: AVAudioPCMBuffer) {
        if case .dropped(let old) = feed.yield(AnalyzerInput(buffer: b)) { let s = Double(old.buffer.frameLength) / format.sampleRate; lock.withLock { fed -= s; lost += s } }
        lock.withLock { fed += Double(b.frameLength) / format.sampleRate; if fed - (marks.last?.0 ?? -1) > 0.09 { marks.append((fed, epoch())); if marks.count > 1500 { marks.removeFirst(500) } } }
    }
    /// macOS says how fast the sound comes. With some headphones it is wrong by half or double, and then every voice would be a giant or a mouse. So the samples are counted as well.
    private func pace(_ said: Double, _ n: Int, _ now: Double) -> Double {
        if said != told { told = said; right = said; since = 0 }
        if now - last > 0.3 || since == 0 { since = now; frames = 0; return right }
        frames += n; guard now - since > 3 else { return right }
        let real = Double(frames) / (now - since); since = now; frames = 0
        let near = abs(real / right - 1) < 0.2 ? right : [8000, 16000, 24000, 32000, 44100, 48000, 96000].min { abs($0 / real - 1) < abs($1 / real - 1) } ?? said
        if near != right, near == maybe { right = near }     // twice the same
        maybe = near; return right
    }
    func pour(_ samples: UnsafePointer<Float>, _ n: Int, _ channels: Int, rate said: Double) {
        let now = CACurrentMediaTime(), rate = pace(said, n, now)
        if mono?.sampleRate != rate { mono = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: rate, channels: 1, interleaved: false); change = mono.flatMap { AVAudioConverter(from: $0, to: format) } }
        guard let mono, let change, let b = AVAudioPCMBuffer(pcmFormat: mono, frameCapacity: AVAudioFrameCount(n)), let to = b.floatChannelData?[0] else { return }
        b.frameLength = AVAudioFrameCount(n); var sum: Float = 0
        for i in 0..<n { var v: Float = 0; for c in 0..<channels { v += samples[i * channels + c] }; v /= Float(channels); if !v.isFinite { v = 0 }; to[i] = v; sum += v * v }
        guard let out = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(Double(n) * format.sampleRate / rate) + 32) else { return }
        var given = false
        change.convert(to: out, error: nil) { _, s in if given { s.pointee = .noDataNow; return nil }; given = true; s.pointee = .haveData; return b }
        if out.frameLength > 0 { give(out) }
        last = now; hear(Double((sum / Float(n)).squareRoot()), Double(n) / rate, now)
    }
    private func hear(_ v: Double, _ seconds: Double, _ now: Double) {
        if v > 0.0003 { sound = now; heard += seconds }
        loudest = max(loudest, v); room = max(0.0002, room + (v - room) * min(1, seconds * (v < room ? 6 : 0.12)))     // what is there all the time: follows down at once, up slowly
        if v > max(tune.least, room * tune.gate) { voice = now; if !speaking { speaking = true; say(["ev": "voice", "on": true, "t": epoch()]) } }
        else { rest(now) }
    }
    /// Somebody stopped speaking, or the program stopped to play in the middle of it.
    func rest(_ now: Double) {
        guard speaking, now - voice > tune.quiet else { return }
        speaking = false; say(["ev": "voice", "on": false, "t": epoch() - (now - voice)])
        if tune.pad > 0, let b = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(tune.pad * format.sampleRate)) {
            b.frameLength = b.frameCapacity
            for p in UnsafeMutableAudioBufferListPointer(b.mutableAudioBufferList) { if let d = p.mData { memset(d, 0, Int(p.mDataByteSize)) } }
            give(b)
        }
    }
    func fresh() -> Double { let v = loudest; loudest = 0; return v }
}

/// Hears the other side of a call. Only while Jarvis is awake and asks for it, and only then macOS shows its own sign for it. Everything is turned into words on this Mac,
/// and nothing is stored: the words go down a private line that only this Mac user can open, and are forgotten. The sound itself never leaves this app.
final class Ears: @unchecked Sendable {
    private let lock = NSLock(), work = DispatchQueue(label: "calls.work", qos: .userInitiated), post = DispatchQueue(label: "calls.post", qos: .userInitiated)
    private var peers: [ObjectIdentifier: (line: Peer, mine: Bool)] = [:], names: [String] = [], tune = Tune(), left = CACurrentMediaTime()
    private var funnel: Funnel?, analyzer: SpeechAnalyzer?, busy = false, turn = 0, filed = false, rest = 0.0, why = ""     // rest: not before this moment again
    private var began = 0.0, closing = 0.0, opens = 0, probe: Tap?
    private var tap: Tap?, held: Set<AudioObjectID> = [], way = 0, tries = 0, pause = 0.0, playing = false, since = 0.0, waits = 0.0, told = "", toldAt = 0.0     // only used on `work`. waits: since when its program is there and plays nothing
    var trouble: String { get { lock.withLock { why } } set { lock.withLock { why = newValue } } }

    var on: Bool { lock.withLock { analyzer != nil } }
    /// For how many seconds nobody has wanted anything from it.
    var alone: Double { lock.withLock { peers.isEmpty ? CACurrentMediaTime() - left : 0 } }
    func wanted() { lock.withLock { left = CACurrentMediaTime() } }     // somebody is there, though perhaps macOS's leave is still missing
    /// What its owner closed stays closed, whoever asks.
    static var closed: Bool { FileManager.default.fileExists(atPath: Line.folder.appendingPathComponent("jarvis.closed").path) }

    /// `live`: it comes from a real call, and so only Jarvis itself gets it.
    func tell(_ d: [String: Any], live: Bool = false) { post.async { for p in self.lock.withLock({ Array(self.peers.values) }) where p.mine || !live { p.line.send(d) } } }
    func add(_ p: Peer, mine: Bool) { lock.withLock { peers[ObjectIdentifier(p)] = (p, mine) }; Task { await self.start() } }
    func remove(_ p: Peer) { if lock.withLock({ peers[ObjectIdentifier(p)] = nil; left = CACurrentMediaTime(); return !peers.values.contains { $0.mine || filed } }) { stop() } }
    /// Whether nobody is there any more for whom it may listen.
    private func nobody(_ live: Bool) -> Bool { !peers.values.contains { $0.mine || !live } }     // the lock is held already
    func set(_ q: [String: Any]) {
        let (engine, sound) = lock.withLock {
            let old = tune; tune.take(q); let new = tune; Tap.patience = new.patience; Tap.queue.async { [funnel] in funnel?.tune = new }
            return (old.locale != new.locale || old.talk != new.talk || old.fast != new.fast, old.apps != new.apps || old.not != new.not || old.ways != new.ways || q["ways"] != nil)
        }
        if engine { stop() } else if sound { work.async { self.way = 0; self.tries = 0; self.pause = 0; self.shut(); self.look() } }     // an engine that stopped is started again by the pulse
    }
    /// Names of people, firms and things that a general speech model would misspell.
    func know(_ n: [String]) { let a = lock.withLock { names = Array(n.prefix(300)); return analyzer }; Task { try? await a?.setContext(self.context()) } }
    private func context() -> AnalysisContext { let c = AnalysisContext(); c.contextualStrings[.general] = lock.withLock { names }; return c }

    /// `files` are for tests: recordings take the place of the call, at the speed they were spoken. Then no sound of this Mac is used at all.
    func start(files: [URL] = []) async {
        let live = files.isEmpty
        guard !live || !Self.closed, lock.withLock({ if analyzer != nil || busy || nobody(live) || live && CACurrentMediaTime() < rest { return false }; busy = true; began = CACurrentMediaTime(); return true }) else { return }
        defer { lock.withLock { busy = false } }
        if live, ["no", "not asked"].contains(Leave.state) { return later(1.5) }     // never brings up macOS's question by itself
        let tune = lock.withLock { self.tune }
        do {
            let place = Locale(identifier: tune.locale), same = { (l: Locale) in l.identifier(.bcp47) == place.identifier(.bcp47) }
            let talks = await SpeechTranscriber.installedLocales.contains(where: same), writes = await DictationTranscriber.installedLocales.contains(where: same)
            guard talks || writes else { throw Trouble("no speech for \(tune.locale) on this Mac") }     // nothing is ever downloaded from here
            let long = tune.talk ? talks : !writes
            let speech = SpeechTranscriber(locale: place, transcriptionOptions: [], reportingOptions: tune.fast ? [.volatileResults, .fastResults] : [.volatileResults], attributeOptions: [.transcriptionConfidence])
            let dictation = DictationTranscriber(locale: place, contentHints: [], transcriptionOptions: [.punctuation], reportingOptions: [.volatileResults, .frequentFinalization], attributeOptions: [.transcriptionConfidence])
            let words: any SpeechModule = long ? speech : dictation
            if let l = long ? await SpeechTranscriber.supportedLocale(equivalentTo: place) : await DictationTranscriber.supportedLocale(equivalentTo: place) { _ = try? await AssetInventory.reserve(locale: l) }
            guard let format = await SpeechAnalyzer.bestAvailableAudioFormat(compatibleWith: [words]) else { throw Trouble("no speech for \(tune.locale)") }
            let a = SpeechAnalyzer(modules: [words], options: .init(priority: .userInitiated, modelRetention: .processLifetime))
            try await a.setContext(context()); try await a.prepareToAnalyze(in: format)
            let (stream, feed) = AsyncStream<AnalyzerInput>.makeStream(bufferingPolicy: .bufferingNewest(3000)), funnel = Funnel(format: format, feed: feed, tune: tune, live: live)
            funnel.say = { [weak self] in self?.tell($0, live: live) }
            try await a.start(inputSequence: stream)
            let id = lock.withLock { turn += 1; analyzer = a; self.funnel = funnel; filed = !live; why = ""; funnel.tune = self.tune; return turn }
            let stale = lock.withLock { self.tune.locale != tune.locale || self.tune.talk != tune.talk || self.tune.fast != tune.fast }
            Task { [weak self] in
                do {
                    if long { for try await r in speech.results { self?.got(r.text, r.isFinal, r.range, funnel) } }
                    else { for try await r in dictation.results { self?.got(r.text, r.isFinal, r.range, funnel) } }
                } catch { if let self, self.lock.withLock({ self.turn == id && self.analyzer != nil }) { self.trouble = error.localizedDescription } }     // ended on purpose is no trouble
                if let self, self.lock.withLock({ self.turn == id && self.analyzer != nil && !self.filed }) { self.later(2); self.stop() }     // it ended by itself. The pulse starts a new one
            }
            if stale || lock.withLock({ nobody(live) }) || live && Self.closed { return stop() }     // whoever listened went away in the meantime
            try? await a.setContext(context())
            if live { work.async { self.way = 0; self.tries = 0; self.pause = 0; self.waits = 0; self.look() } } else { try await play(files, into: funnel, id); stop() }
        } catch { trouble = error.localizedDescription; later(4); if on { stop() } else { tell(["ev": "state", "on": false, "trouble": trouble]) } }
    }
    private func later(_ s: Double) { lock.withLock { rest = max(rest, CACurrentMediaTime() + s) } }
    func hear(_ files: [URL]) { later(3); stop(); Task { try? await Task.sleep(for: .milliseconds(300)); await self.start(files: files) } }
    private func play(_ files: [URL], into funnel: Funnel, _ id: Int) async throws {
        var next = ContinuousClock.now
        for file in files {
            let f = try AVAudioFile(forReading: file), from = f.processingFormat, step = Int(from.sampleRate / 50)
            guard let all = AVAudioPCMBuffer(pcmFormat: from, frameCapacity: AVAudioFrameCount(f.length)) else { throw Trouble("cannot read it") }
            try f.read(into: all); let n = Int(all.frameLength)
            for i in stride(from: 0, to: n + step * 75, by: step) {     // a second and a half of quiet follow
                guard lock.withLock({ turn == id && analyzer != nil }) else { return }
                if i >= n, i < n + step { tell(["ev": "spoken", "file": file.lastPathComponent, "t": epoch()]) }
                nonisolated(unsafe) let whole = all
                Tap.queue.async {
                    if i + step <= n { funnel.pour(whole.floatChannelData![0] + i, step, 1, rate: from.sampleRate) }
                    else { [Float](repeating: 0, count: step).withUnsafeBufferPointer { funnel.pour($0.baseAddress!, step, 1, rate: from.sampleRate) } }
                }
                next += .milliseconds(20); try await Task.sleep(until: next)
            }
        }
        try await Task.sleep(for: .milliseconds(500))
    }
    private func got(_ text: AttributedString, _ final: Bool, _ range: CMTimeRange, _ f: Funnel) {
        let t = String(text.characters); if t.trimmingCharacters(in: .whitespaces).isEmpty { return }
        f.spoken = CACurrentMediaTime()
        let sure = text.runs.compactMap { $0.transcriptionConfidence }     // of a language it does not know it makes English words, and is not sure of them
        tell(["ev": "words", "text": t, "final": final, "from": f.when(range.start.seconds), "to": f.when(range.end.seconds), "t": epoch(), "sure": sure.isEmpty ? -1 : sure.reduce(0, +) / Double(sure.count)], live: f.live)
    }

    // ---- which sound, all on `work`
    private func shut() { tap?.stop(on ? Tap.patience : 3); tap = nil; if !on || Self.closed { probe?.stop(); probe = nil } }
    private func open(_ tune: Tune, _ all: [Program], _ ids: Set<AudioObjectID>, _ funnel: Funnel) {
        shut(); guard on, !Self.closed else { return }
        guard !["no", "not asked"].contains(Leave.state) else { trouble = "macOS does not allow it any more"; return stop() }
        opens += 1; held = ids; let w = tune.ways[way % tune.ways.count], t = Tap(playing ? w : w.replacingOccurrences(of: "wait", with: "")); tap = t
        do {
            try t.start(Array(ids), not: Array(ids), got: { p, n, c, rate in funnel.pour(p, n, c, rate: rate) }, failed: { [weak self, weak t] why in
                guard let self else { return }
                self.work.async { if let t, self.tap === t { self.trouble = why; self.next(tune) } }
            })
            trouble = ""
        } catch { trouble = error.localizedDescription; next(tune) }
    }
    private func next(_ tune: Tune, same: Bool = false) { shut(); if same { return }; way += 1; tries += 1; if tries % tune.ways.count == 0 { pause = CACurrentMediaTime() + 3 } }     // after one round through all of them it takes its time

    /// Twice a second: whether the sound still comes, from the right programs and in the right form. When a way gives nothing although the program plays, the next one is tried.
    func look() {
        let (tune, funnel, live) = lock.withLock { (self.tune, self.funnel, analyzer != nil && !filed) }
        guard live, let funnel else { return shut() }
        if Self.closed { return stop() }
        let now = CACurrentMediaTime(), all = Program.all()
        if tune.apps.isEmpty, !tune.ways[way % tune.ways.count].hasPrefix("all") { way = tune.ways.firstIndex { $0.hasPrefix("all") } ?? way }
        let everything = tune.ways[way % tune.ways.count].hasPrefix("all"), mine = all.filter { $0.fits(everything ? tune.not : tune.apps) }, ids = Set(mine.map(\.id)), plays = everything ? all.contains { !$0.fits(tune.not) && $0.plays } : mine.contains(where: \.plays)
        if plays, !playing { since = now }
        playing = plays
        let there = everything || !ids.isEmpty; if !there || plays { waits = 0 } else if waits == 0 { waits = now }
        let (last, sound, heard) = Tap.queue.sync { if funnel.last > 0, now - funnel.last > 0.6 { funnel.rest(now) }; return (funnel.last, funnel.sound, funnel.heard) }
        if let t = tap {
            if ids.isEmpty, !everything { shut() }
            else if t.old && now - t.born > 1.5 || !ids.subtracting(held).isEmpty { shut(); if plays { open(tune, all, ids, funnel) } }     // one that went away is no reason: it just says nothing any more
            else if plays, now - max(t.born, last, since) > tune.first { next(tune, same: last > t.born) }
            else if plays, tune.mute > 0, now - max(t.born, sound, since) > tune.mute { next(tune) }
        } else if there, now >= pause, plays || now - waits > 20 { open(tune, all, ids, funnel) }     // macOS keeps the start until the program plays, and one that is kept can hardly be ended. So it begins with the sound, and only when nobody ever says that it plays, without that
        let state = "\(tap?.way ?? "none") \(plays) \(heard > 0) \(trouble)"
        if state != told || now - toldAt > 5 {
            told = state; toldAt = now
            tell(["ev": "state", "on": tap != nil, "way": tap?.way ?? "", "plays": plays, "flows": last > 0 && now - last < 1, "heard": heard, "rate": tap?.rate ?? 0, "programs": ids.count, "tries": tries, "trouble": trouble, "opens": opens, "right": funnel.pace, "lost": funnel.lost, "quiet": funnel.spoken > 0 ? now - funnel.spoken : -1, "out": words(Tap.output, kAudioObjectPropertyName), "kind": Int(number(Tap.output, kAudioDevicePropertyTransportType))], live: true)
        }
    }

    /// How loud the chosen programs and everything together are for a moment. So one can tell a quiet call from a way that hears nothing.
    func compare(_ seconds: Double, _ way: String, _ done: @escaping ([String: Any]) -> Void) {
        let (tune, funnel, live) = lock.withLock { (self.tune, self.funnel, analyzer != nil && !filed) }
        guard live, let funnel else { return done(["error": "FAILED", "why": "I do not listen now"]) }
        work.async {
            guard self.on, !Self.closed, !["no", "not asked"].contains(Leave.state) else { return done(["error": "FAILED", "why": "I do not listen now"]) }
            let t = Tap(way), box = Loud(); self.probe?.stop(); self.probe = t
            do { try t.start([], not: Program.all().filter { $0.fits(tune.not) }.map(\.id), got: { p, n, c, _ in box.add(p, n * c) }, failed: { _ in }) } catch { t.stop(); return done(["error": "FAILED", "why": error.localizedDescription]) }
            Tap.queue.sync { _ = funnel.fresh() }
            self.work.asyncAfter(deadline: .now() + min(5, max(0.5, seconds))) { let (a, b) = Tap.queue.sync { (box.most, funnel.fresh()) }; t.stop(Tap.patience); done(["ok": true, "all": a, "apps": b]) }
        }
    }

    func stop() {
        let (f, a) = lock.withLock { let r = (funnel, analyzer); funnel = nil; analyzer = nil; filed = false; if closing == 0 { closing = CACurrentMediaTime() }; return r }
        work.async { self.shut(); self.lock.withLock { self.closing = 0 } }; f?.feed.finish()
        if let a { Task { await a.cancelAndFinishNow() }; tell(["ev": "state", "on": false, "trouble": trouble]) }
    }
    func again() { lock.withLock { rest = 0 }; stop() }     // the pulse starts it again
    /// Twice a second.
    func pulse() { if lock.withLock({ closing > 0 && CACurrentMediaTime() - closing > 8 }) { _exit(1) }; if on { work.async { self.look() } } else if lock.withLock({ !peers.isEmpty }) { Task { await start() } } }

    var hello: [String: Any] { let f = lock.withLock { funnel }, heard = Tap.queue.sync { f?.heard ?? 0 }; let starts = lock.withLock { busy ? CACurrentMediaTime() - began : 0 }; return ["ok": true, "version": 2, "starts": starts, "macos": ProcessInfo.processInfo.operatingSystemVersionString, "leave": Leave.state, "on": on, "heard": heard, "trouble": trouble] }
}
final class Loud: @unchecked Sendable { var most = 0.0; func add(_ p: UnsafePointer<Float>, _ n: Int) { var s: Float = 0; for i in 0..<n { s += p[i] * p[i] }; if n > 0 { most = max(most, Double((s / Float(n)).squareRoot())) } } }

let ears = Ears()

@MainActor final class App: NSObject, NSApplicationDelegate {
    private var line: Line?, pulse: Timer?, asked = 0
    private let awake = ProcessInfo.processInfo.beginActivity(options: .userInitiatedAllowingIdleSystemSleep, reason: "hears the other side of a call")     // an app without a window is slowed down after a while, and then the words would come late. It only lives as long as a call
    func applicationDidFinishLaunching(_: Notification) {
        if let id = Bundle.main.bundleIdentifier, NSRunningApplication.runningApplications(withBundleIdentifier: id).count > 1 { return NSApp.terminate(nil) }
        let line = Line("calls.sock") { p in
            while let q = p.next() {
                switch q["op"] as? String {
                case "hello": ears.wanted(); var h = ears.hello; h["mine"] = Owner.knows(pid_t(q["pid"] as? Int ?? Int(p.pid))); p.send(h)     // pid: to try that out with a running Jarvis
                case "ask":     // only when Jarvis asks for it, and Jarvis only does that with its owner's word. The answer is a click on macOS's own question
                    DispatchQueue.main.async { self.asked += 1; NSApp.activate() }
                    Leave.ask { yes in p.send(["ok": true, "leave": yes ? "yes" : Leave.state]); DispatchQueue.main.async { self.asked -= 1 } }
                case "names": ears.know(q["names"] as? [String] ?? []); p.send(["ok": true])
                case "tune": ears.set(q); p.send(["ok": true])
                case "programs": p.send(["ok": true, "programs": Program.all().map { ["name": $0.name, "plays": $0.plays] }])
                case "compare": ears.compare(q["seconds"] as? Double ?? 2, q["way"] as? String ?? "all") { p.send($0) }
                case "listen": let mine = Owner.knows(p.pid); ears.set(q); p.send(["ok": true, "leave": Leave.state, "mine": mine]); ears.add(p, mine: mine); while p.next() != nil {}; ears.remove(p); return
                case "hear": let f = (q["files"] as? [String] ?? []).map { URL(fileURLWithPath: $0) }; if !f.isEmpty { ears.hear(f) }; p.send(["ok": true])
                case "again": ears.again(); p.send(["ok": true])
                case "quit": p.send(["ok": true]); DispatchQueue.main.async { NSApp.terminate(nil) }
                default: p.send(["error": "FAILED", "why": "I do not know that request"])
                }
            }
        }
        do { try line.start(); self.line = line } catch { NSLog("Jarvis Calls: \(error.localizedDescription)") }
        pulse = Timer.scheduledTimer(withTimeInterval: 0.5, repeats: true) { _ in
            ears.pulse()
            MainActor.assumeIsolated { if ears.alone > 90, self.asked <= 0 { NSApp.terminate(nil) } }     // it is only there while there is a call. Jarvis starts it again
        }
    }
}

MainActor.assumeIsolated {
    let app = App()
    NSApplication.shared.delegate = app
    NSApplication.shared.setActivationPolicy(.accessory)
    withExtendedLifetime(app) { NSApplication.shared.run() }
}
