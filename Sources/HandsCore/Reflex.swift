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

/// What the engine needs from outside: the pictures, the look before a press, and the hand. The app gives it the real screen, a test a made-up one.
public protocol Ground {
    var now: Double { get }
    var pointer: CGPoint { get }
    /// The newest picture that was not looked at yet. Nil when none comes in so many seconds.
    func picture(_ wait: Double) async -> (found: [CGRect], at: Double)?
    /// Starts to look at what is there, while the hand is still on its way.
    func check(_ p: CGPoint)
    /// Waits for that look. It says why the place must not be pressed, or nil.
    func verdict() async -> String?
    func move(_ p: CGPoint)
    /// False when nothing may be pressed any more.
    func press(_ p: CGPoint) async -> Bool
    /// Why it has to end now, for example because the owner took over.
    var over: String? { get }
    func told(_ r: Reflex)
}

extension Reflex {
    /// The way of the hand to a thing: 20 ms for 70 points, 40 for 140 and 90 for 470, quick in the middle and always towards where the thing is now.
    struct Trip {
        var rect: CGRect
        let from: CGPoint, start, time: Double
        init(from: CGPoint, to r: CGRect, at: Double) { let d = hypot(r.midX - from.x, r.midY - from.y); self.from = from; rect = r; start = at; time = d < 3 ? 0 : min(0.12, 0.09 * pow(d / 470, 0.75)) }
        func at(_ now: Double) -> CGPoint {
            let t = time > 0 ? max(0, min(1, (now - start) / time)) : 1, part = t * t * (3 - 2 * t)
            return CGPoint(x: from.x + (rect.midX - from.x) * part, y: from.y + (rect.midY - from.y) * part)
        }
    }

    /// Goes on until something ends it, and gives back what that was. Nothing is pressed that did not pass the check on just that point,
    /// and right before the press the newest picture has to show the thing still under it.
    public mutating func run(_ g: some Ground) async -> String {
        var trip: Trip?, looked: CGPoint?, passed: (p: CGPoint, at: Double)?, wait = 0.04
        while !Task.isCancelled {
            let new = await g.picture(wait), now = g.now, move = new.map { see($0.found, at: $0.at, now: now) } ?? quiet(now: now)
            if let why = g.over { return why }
            wait = 0.04
            guard case .press(let r) = move else {
                if case .end(let why) = move { return why }
                trip = nil; looked = nil; passed = nil; continue
            }
            if let ok = passed, r.contains(ok.p), now - ok.at < 0.05 {
                guard await g.press(ok.p) else { return g.over ?? "" }
                pressed(r, now: g.now); g.told(self)
                trip = nil; passed = nil; continue
            }
            passed = nil
            if trip.map({ !Self.same($0.rect, r) }) ?? true { trip = Trip(from: g.pointer, to: r, at: now); looked = nil }
            trip!.rect = r
            let left = trip!.start + trip!.time - now, step = max(0.003, trip!.time / 9)
            // The look takes some milliseconds, so it starts on the way. A thing that went on from there is looked at again where it is now.
            if left < 0.03, looked.map({ !r.insetBy(dx: r.width * 0.2, dy: r.height * 0.2).contains($0) }) ?? true { looked = CGPoint(x: r.midX, y: r.midY); g.check(looked!) }
            if left > 0 { g.move(trip!.at(now + step)); wait = min(step, left); continue }
            g.move(looked!)
            if let why = await g.verdict() { return why }
            passed = (looked!, g.now); looked = nil; wait = 0
        }
        return g.over ?? ""
    }

    /// Why a thing must not be pressed by the reflex, or nil. It never asks, so whatever would need a question is left alone, and so is everything that takes words.
    /// `names` are all it goes by: what Claude called it and what macOS says. Without any, it could be the arrow that sends what was written.
    public static func refuses(role: String, names: [String], bundle: String, drafting: Bool, place: Safety.Readers) -> String? {
        if role == "password" { return "that is a password field" }
        if ["field", "textarea", "search"].contains(role) { return "that is a text field" }
        for (i, name) in (names.contains { !$0.isEmpty } ? names.filter { !$0.isEmpty } : [""]).enumerated() {
            let t = Target(role: i == 0 && !role.isEmpty ? role : "button", label: name)
            func passes(_ drafting: Bool, _ place: Safety.Readers) -> Bool { Safety.check(.click(1), target: t, focus: nil, bundle: bundle, drafting: drafting, place: place) == .allow }
            if passes(true, .other) || passes(true, place) || (!drafting && passes(false, place)) { continue }
            return name.isEmpty ? "words are waiting there, and nothing says whether a click would send them" : "“\(String(name.prefix(40)))” needs the owner's own yes"
        }
        return nil
    }
}
