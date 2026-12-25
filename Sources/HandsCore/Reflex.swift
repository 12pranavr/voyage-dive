import CoreGraphics
import Foundation

/// Decides when to press: what is in the pictures goes in, presses come out. It knows nothing about the screen, so it can be tried without one.
/// It presses one thing at a time and waits for a picture that shows what the press did, so a thing that does not react costs three clicks at most.
public struct Reflex: Sendable {
    public enum Move: Equatable, Sendable { case wait, press(CGRect), end(String) }
    /// Something in the last picture. `shown`: the first picture with it. `doubt`: it was there from the start beside the one that was asked for, so it may only look like it.
    /// `tries`: how often it was pressed without going away, `turn`: which press the last of them was.
    private struct Thing { var rect: CGRect, shown: Double, doubt: Bool, tries = 0, turn = 0 }

    public static let patience = 0.2, idle = 5.0, useless = 3
    private let end: Double, most: Int, asked: CGPoint
    /// `first` is the time of the first picture, `good` of the one in which something last went away after a press. `works`: one of the doubtful things did.
    private var things: [Thing] = [], seen = -1.0, waits: (thing: Thing, at: Double)?, failed = 0, first = 0.0, good = 0.0, works = false, busy: Double, total = 0.0
    public private(set) var presses = 0

    /// `asked` is the place the owner's words were about. Without `most` only the time ends it.
    public init(start: Double, seconds: Double, most: Int = 0, asked: CGPoint) { end = start + seconds; self.most = most; self.asked = asked; busy = start }

    /// Average time from the picture that showed a thing to the press on it, in milliseconds.
    public var ms: Int { presses == 0 ? 0 : Int((total / Double(presses) * 1000).rounded()) }

    /// The same thing in the next picture, also when it moved a little. The thing next to it is another one.
    static func same(_ a: CGRect, _ b: CGRect) -> Bool {
        let o = a.intersection(b)
        return !o.isNull && o.width * o.height > 0.3 * min(a.width * a.height, b.width * b.height)
    }

    /// A picture: what is in it and when it was made. All times are seconds since the Mac started.
    public mutating func see(_ found: [CGRect], at: Double, now: Double) -> Move {
        guard at >= seen else { return next(now) }     // it was overtaken by a newer one
        let new = seen < 0
        if new { first = at; good = at }
        things = found.map { r in
            guard var t = things.first(where: { Self.same($0.rect, r) }) else { return Thing(rect: r, shown: at, doubt: new && found.count > 1 && !r.contains(asked)) }
            t.rect = r
            return t
        }
        seen = at
        judge(at)
        return next(now)
    }
    /// No new picture came, so what the last one showed still stands. A new one can be on its way for a moment.
    public mutating func quiet(now: Double) -> Move { if seen >= 0 { judge(now - 0.05) }; return next(now) }

    /// What the last press did. Only what the screen showed after it can tell.
    private mutating func judge(_ at: Double) {
        guard let w = waits else { return }
        if let i = things.firstIndex(where: { Self.same($0.rect, w.thing.rect) }) {
            waits?.thing.rect = things[i].rect     // it may move on
            if at >= w.at + Self.patience { failed += 1; waits = nil; things[i].shown = at }
        } else if at > w.at { failed = 0; waits = nil; good = at; if w.thing.doubt { works = true } }
    }

    private mutating func next(_ now: Double) -> Move {
        if most > 0, presses >= most { return .end("that was all, \(presses) times") }
        if failed >= Self.useless { return .end("it does not react to my clicks") }
        if now >= end { return .end("the time is over") }
        guard waits == nil else { return .wait }
        func ready(_ t: Thing) -> Bool {
            // What stayed while others went away after a click is hardly one of them. It gets another click only when nothing else is there.
            if t.tries > 0 { return t.tries < Self.useless && (t.turn == presses || now - good >= 0.5) }
            return !t.doubt || works || now - first >= 1
        }
        /// The one that is there longest goes first, and of those that came together the one nearest to the place that was asked for.
        func rank(_ t: Thing) -> (Int, Double, Double) { (t.tries, t.doubt && !works ? first + 1 : t.shown, hypot(t.rect.midX - asked.x, t.rect.midY - asked.y)) }
        let free = things.filter(ready).min { rank($0) < rank($1) }
        guard let free else { return now - busy >= Self.idle ? .end("there was nothing to press for \(Int(Self.idle)) seconds") : .wait }
        busy = now
        return .press(free.rect)
    }

    /// The press on this thing went out.
    public mutating func pressed(_ r: CGRect, now: Double) {
        guard let i = things.firstIndex(where: { $0.rect == r }) else { return }
        presses += 1; things[i].tries += 1; things[i].turn = presses; total += max(0, now - things[i].shown); waits = (things[i], now); busy = now
    }
}

extension Reflex {
    /// Goes on until something ends it, and gives back what that was. `picture` gives the newest one that was not looked at yet, or nil when none comes in a moment; with `false` it does not wait.
    /// `check` says why a place must not be pressed. Nothing is pressed that did not pass it right before, and the newest picture has to show the thing still there.
    public mutating func run(clock: () -> Double, picture: (Bool) async -> (found: [CGRect], at: Double)?, check: (CGPoint) async -> String?, press: (CGPoint) async -> Bool, told: (Reflex) -> Void) async -> String {
        var passed: (rect: CGRect, at: Double)?, wait = true
        while !Task.isCancelled {
            let new = await picture(wait), move = new.map { see($0.found, at: $0.at, now: clock()) } ?? quiet(now: clock())
            wait = true
            switch move {
            case .wait: passed = nil
            case .end(let why): return why
            case .press(let r):
                let p = CGPoint(x: r.midX, y: r.midY)
                if let ok = passed, ok.rect.contains(p), clock() - ok.at < 0.06 {
                    passed = nil
                    guard await press(p) else { return "" }
                    pressed(r, now: clock()); told(self)
                } else {
                    if let why = await check(p) { return why }
                    passed = (r, clock()); wait = false
                }
            }
        }
        return ""
    }
}
