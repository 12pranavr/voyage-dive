import AppKit
import CoreAudio
import HandsCore

/// Hears a yes or no while a question is open. It listens to Jarvis's ears itself, so that nothing else, not Jarvis's brain either, can answer in the owner's place.
/// It never switches the microphone on: when nobody listens anyway, only a click counts.
final class Ear: @unchecked Sendable {
    /// `live`: the ears have a microphone open. A recording could stand in its place, and then nobody said anything.
    let live: Bool
    private let peer: Peer, front: String
    private var room: SpokenAnswer.Room
    private init(_ p: Peer, _ f: String, live l: Bool) { peer = p; front = f; live = l; room = Self.room(p, f) }
    private static func room(_ p: Peer, _ front: String) -> SpokenAnswer.Room { SpokenAnswer.room(Sound.players(without: [p.pid, getpid()]), front: front) }

    /// Which program the ears are is written down when this app is built, and sealed with its signature. Without the seal the note is worth nothing.
    static let need: String? = sealed(Bundle.main.bundleURL) ? Bundle.main.object(forInfoDictionaryKey: "VoyageEars") as? String : nil
    static func sealed(_ app: URL) -> Bool {
        var code: SecStaticCode?
        return SecStaticCodeCreateWithPath(app as CFURL, [], &code) == errSecSuccess && code.map { SecStaticCodeCheckValidity($0, [], nil) } == errSecSuccess
    }

    /// `front` is the app in front.
    static func open(_ front: String) async -> Ear? {
        await withCheckedContinuation { c in
            DispatchQueue.global(qos: .userInitiated).async {
                guard let need, let p = Line.call("jarvis.sock", need: need), p.send(["op": "hello"]), p.next()?["on"] as? Bool == true,
                      p.send(["op": "listen"]), p.next()?["ok"] as? Bool == true else { return c.resume(returning: nil) }
                let live = Sound.hears(p.pid)
                // When macOS does not say so, the ears are told to start over. They come back at the real microphone, and say it.
                if !live, let q = Line.call("jarvis.sock", need: need) { q.send(["op": "tune"]); _ = q.next(); q.hangUp() }
                c.resume(returning: Ear(p, front, live: live))
            }
        }
    }

    /// Tells an answer what the Mac plays right now. Before the question is shown as well, so that its sign is right from the start.
    func tell(_ a: inout SpokenAnswer) { _ = a.hear(["ev": "sound", "on": room == .loud], now: CACurrentMediaTime()); if room == .work { _ = a.hear(["ev": "work"], now: CACurrentMediaTime()) } }

    /// `turned` is called whenever it changes how the question can be answered, `done` with the answer, `lost` when the ears went away without one.
    func hear(_ first: SpokenAnswer, turned: @escaping @Sendable (SpokenAnswer) -> Void, done: @escaping @Sendable (Bool) -> Void, lost: @escaping @Sendable () -> Void) {
        Thread.detachNewThread { [self] in
            var answer = first, told = (first.strict, first.counts), looked = 0.0
            while true {
                var e: [String: Any] = [:]
                if peer.waits(80) { guard let l = peer.next() else { return lost() }; e = l }
                // First who plays, then what was heard, so that a word from a video never comes before the news that a video plays.
                if CACurrentMediaTime() - looked > 0.2 {
                    let now = Self.room(peer, front); looked = CACurrentMediaTime()
                    if now != room { room = now; tell(&answer) }
                }
                if let yes = answer.hear(e, now: CACurrentMediaTime()) { return done(yes) }
                if told != (answer.strict, answer.counts) { told = (answer.strict, answer.counts); turned(answer) }
            }
        }
    }
    func stop() { peer.hangUp() }
}

/// What macOS tells about the sound of other programs. It is only asked who uses a microphone or a speaker. Nothing is recorded for it.
enum Sound {
    private static func get<T>(_ o: AudioObjectID, _ what: AudioObjectPropertySelector, _ none: T, out: Bool = false) -> T? {
        var a = AudioObjectPropertyAddress(mSelector: what, mScope: out ? kAudioObjectPropertyScopeOutput : kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain), v = none, n = UInt32(MemoryLayout<T>.size)
        return withUnsafeMutablePointer(to: &v) { AudioObjectGetPropertyData(o, &a, 0, nil, &n, $0) } == noErr ? v : nil
    }
    private static func programs() -> [AudioObjectID]? {
        let all = AudioObjectID(kAudioObjectSystemObject)
        var a = AudioObjectPropertyAddress(mSelector: kAudioHardwarePropertyProcessObjectList, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain), n: UInt32 = 0
        guard AudioObjectGetPropertyDataSize(all, &a, 0, nil, &n) == noErr, n > 0 else { return nil }
        var v = [AudioObjectID](repeating: 0, count: Int(n) / MemoryLayout<AudioObjectID>.size)
        return AudioObjectGetPropertyData(all, &a, 0, nil, &n, &v) == noErr ? v : nil
    }
    static func hears(_ pid: pid_t) -> Bool {
        programs()?.contains { get($0, kAudioProcessPropertyPID, pid_t(0)) == pid && get($0, kAudioProcessPropertyIsRunningInput, UInt32(0)) == 1 } == true
    }
    /// The programs that have the speakers open, by their names for macOS. Nobody when the sound is off or goes into earphones at the cable. Nil when macOS does not say.
    static func players(without: Set<pid_t>) -> [String]? {
        guard let all = programs() else { return nil }
        let speaker = get(AudioObjectID(kAudioObjectSystemObject), kAudioHardwarePropertyDefaultOutputDevice, AudioObjectID(0)) ?? 0
        if get(speaker, kAudioDevicePropertyMute, UInt32(0), out: true) == 1 || get(speaker, kAudioDevicePropertyDataSource, UInt32(0), out: true) == 0x6864_706E { return [] }     // 'hdpn'
        return all.filter { get($0, kAudioProcessPropertyIsRunningOutput, UInt32(0)) == 1 && !without.contains(get($0, kAudioProcessPropertyPID, pid_t(0)) ?? 0) }.map { get($0, kAudioProcessPropertyBundleID, "" as CFString) as String? ?? "" }
    }
}
