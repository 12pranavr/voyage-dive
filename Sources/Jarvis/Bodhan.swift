import Foundation
import Listening
import QuartzCore

/// Ears that know what the first ones do not.
protocol Second: AnyObject {
    func warm() throws
    func hear(_ sound: [Float], langs: [String], form: Bodhan.Form) throws -> Bodhan.Heard
}
extension Bodhan: Second {}

/// Looks after the second ears: the big ones for 27 languages, see Sources/Listening, or the small ones for Kannada, see Tiny. They need memory, and films are made on this Mac too: so they come when the microphone opens and go half a minute after it closed.
/// All of it happens on a queue of its own, one thing after the other, and nobody ever waits for them to come.
final class Keeper: @unchecked Sendable {
    private let queue = DispatchQueue(label: "second ears", qos: .utility, autoreleaseFrequency: .workItem), lock = NSLock()
    private var ears: Second?     // only the queue touches them
    private var now = "asleep", turn = 0, asked = 0, falls = 0
    static var there: Bool { Bodhan.there || Tiny.there }
    /// "asleep" while the microphone is closed, then "loading", then "ready", or what went wrong.
    var state: String { lock.withLock { now } }

    func open() {
        guard lock.withLock({ turn += 1; if now == "loading" || now == "ready" { return false }; now = "loading"; return true }) else { return }
        queue.async { [self] in
            do { let new: Second = Bodhan.there ? try Bodhan() : try Tiny(); try new.warm(); ears = new; lock.withLock { now = "ready" } }
            catch { lock.withLock { now = error.localizedDescription }; NSLog("Jarvis, second ears: \(error.localizedDescription)") }
        }
    }
    /// New settings close the microphone for a moment only, and then they stay.
    func close() {
        let mine = lock.withLock { turn += 1; return turn }
        queue.asyncAfter(deadline: .now() + 30) { [self] in
            if lock.withLock({ if turn != mine { return false }; if now == "ready" { now = "asleep" }; return true }) { ears = nil }
        }
    }
    /// This sound as words, in English letters unless `form` says something else, or `why` there are none. Of all the questions that wait for their turn only the newest is still of use to anybody.
    func also(_ sound: [Float], _ q: [String: Any]) -> [String: Any] {
        let began = CACurrentMediaTime(), (state, mine) = lock.withLock { asked += 1; return (now, asked) }
        guard ["asleep", "loading", "ready"].contains(state) else { return ["error": "FAILED", "why": state] }
        do {
            var texts: [[String: Any]] = [], why = state
            if state == "ready" {
                try queue.sync { try autoreleasepool {
                    guard lock.withLock({ asked == mine }), let h = try ears?.hear(sound, langs: q["langs"] as? [String] ?? Bodhan.spoken, form: Bodhan.Form(rawValue: q["form"] as? String ?? "") ?? .latin) else { return why = "too late" }
                    if h.text.isEmpty { why = h.why } else { texts = [["lang": h.lang, "text": h.text, "share": h.share].merging(h.sure < 0 ? [:] : ["sure": h.sure]) { $1 }] }
                } }
            }
            let r: [String: Any] = ["ok": true, "ms": Int((CACurrentMediaTime() - began) * 1000), "texts": texts]
            return texts.isEmpty ? r.merging(["why": why]) { $1 } : r
        } catch {     // they fell over: they are fetched anew, but not for ever
            if lock.withLock({ falls += 1; now = falls > 3 ? error.localizedDescription : "asleep"; return falls <= 3 }) { open() }
            return ["error": "FAILED", "why": error.localizedDescription]
        }
    }
}
