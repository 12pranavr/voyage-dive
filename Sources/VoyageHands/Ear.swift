import AppKit
import HandsCore

/// Hears a yes or no while a question is open. It listens to Jarvis's ears itself, so that nothing else, not Jarvis's brain either, can answer in the owner's place.
/// It never switches the microphone on: when nobody listens anyway, only a click counts.
final class Ear: @unchecked Sendable {
    private let peer: Peer
    private init(_ p: Peer) { peer = p }

    /// Which program the ears are is written down when this app is built, and sealed with its signature.
    static func open() async -> Ear? {
        guard let need = Bundle.main.object(forInfoDictionaryKey: "VoyageEars") as? String else { return nil }
        return await withCheckedContinuation { c in
            DispatchQueue.global(qos: .userInitiated).async {
                guard let p = Line.call("jarvis.sock", need: need), p.send(["op": "hello"]), p.next()?["on"] as? Bool == true,
                      p.send(["op": "listen"]), p.next()?["ok"] as? Bool == true else { return c.resume(returning: nil) }
                c.resume(returning: Ear(p))
            }
        }
    }

    /// `strict` is called once a bare "yes" is not enough any more, `done` with the answer, `lost` when the ears went away without one.
    func hear(_ first: SpokenAnswer, strict: @escaping @Sendable () -> Void, done: @escaping @Sendable (Bool) -> Void, lost: @escaping @Sendable () -> Void) {
        Thread.detachNewThread { [peer] in
            var answer = first, told = first.strict
            while true {
                var e: [String: Any] = [:]
                if peer.waits(80) { guard let l = peer.next() else { return lost() }; e = l }
                if let yes = answer.hear(e, now: CACurrentMediaTime()) { return done(yes) }
                if answer.strict, !told { told = true; strict() }
            }
        }
    }
    func stop() { peer.hangUp() }
}
