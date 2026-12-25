import CoreGraphics
import Testing
@testable import HandsCore

private struct Stop: Error {}
/// Plays a drag with a hand that only notes. `stop`: the owner stops it when the hand asks for this time. Gives what the hand did and how long it would have taken.
private func played(_ c: Carry, stop: Int = 0, mac: Bool = false) async -> (hand: [(Carry.Grip, CGPoint)], ms: Int, stopped: Bool, asked: Int) {
    var hand: [(Carry.Grip, CGPoint)] = [], ms = 0, n = 0, stopped = false
    do { try await c.play(ok: { n += 1; if n == stop { throw Stop() } }, carried: { mac }, sleep: { ms += $0 }) { hand.append(($0, $1)) } } catch { stopped = true }
    return (hand, ms, stopped, n)
}

@Test func aDragInsideOneWindowIsQuick() async {
    let a = CGPoint(x: 200, y: 300)
    for d in stride(from: 6.0, through: 2000, by: 37) {
        let b = CGPoint(x: a.x + d * 0.8, y: a.y + d * 0.6), c = Carry.quick(from: a, to: b), far = c.way.map { hypot($0.x - a.x, $0.y - a.y) }, p = await played(c)
        #expect((160...250).contains(p.ms) && (8...16).contains(c.way.count) && c.pause == 8)
        #expect(c.way.last == b && zip(far, far.dropFirst()).allSatisfy { $0 < $1 }, "it goes straight there")
        // An app that waits for some points sees the start of a drag, not a jump.
        #expect(far[0] <= max(24, d * 0.012) && far[0] < d * 0.05, "\(d): \(far[0])")
        #expect(p.hand.map(\.0) == [.down] + c.way.map { _ in .move } + [.up] && p.hand.last?.1 == b && !p.stopped)
        // The app has the last word before every step, also before the button comes up.
        #expect(p.asked == c.way.count + 1)
    }
    #expect(Carry.quick(from: a, to: CGPoint(x: 270, y: 300)).way.count == 8 && Carry.quick(from: a, to: CGPoint(x: 1400, y: 300)).way.count == 16)
}
@Test func filesOtherWindowsAndHeldKeysTakeTheirTime() async {
    let a = CGPoint(x: 10, y: 20), b = CGPoint(x: 490, y: 260), slow = Carry.slow(from: a, to: b), p = await played(slow, mac: true)
    #expect(p.ms == 120 + 24 * 14 + 160 && slow.way.count == 24 && slow.way[0] == CGPoint(x: 30, y: 30) && slow.way[11] == CGPoint(x: 250, y: 140))
    func way(_ bundle: String = "com.google.Chrome", one: Bool = true, held: Bool = false, again: Bool = false) -> Carry { .fitting(from: a, to: b, bundle: bundle, one: one, held: held, again: again) }
    #expect(way() == .quick(from: a, to: b))
    #expect(way("com.apple.finder") == slow && way(one: false) == slow && way(held: true) == slow && way(again: true) == slow)
}
@Test func aStoppedDragPutsTheThingBack() async {
    let a = CGPoint(x: 40, y: 50), b = CGPoint(x: 640, y: 450)
    for c in [Carry.quick(from: a, to: b), .slow(from: a, to: b)] {
        for n in 1...c.way.count + 1 {
            let p = await played(c, stop: n)
            #expect(p.stopped && p.asked == n && p.hand.filter { $0.0 == .up }.count == 1)
            #expect(p.hand.suffix(2).map(\.0) == [.move, .up] && p.hand.suffix(2).allSatisfy { $0.1 == a }, "never half way, where a bin may be")
            #expect(p.hand.count == n + 2, "nothing moves after the stop but the way back")
        }
    }
}
@Test func whatMacOSCarriesHasMoreTimeAtTheGoal() async {
    let c = Carry.quick(from: .zero, to: CGPoint(x: 300, y: 0)), own = await played(c), mac = await played(c, mac: true)
    #expect(mac.ms - own.ms == 100 && c.rest > 50 && c.rest + c.more == Carry.slow(from: .zero, to: .zero).rest)
}
@Test func theSameDragOnceMoreIsNotTheQuickOne() {
    var d = Dragged()
    // Another card from the same pile is no second try, nor one that lies somewhere else now, nor one from long ago.
    let all: [(String, Double, Double, Bool)] = [("Bread", 100, 10, false), ("Bread", 104, 14, true), ("Milk", 104, 15, false), ("Milk", 400, 16, false), ("Milk", 400, 90, false)]
    for (what, x, now, again) in all { let said = d.again(what, CGPoint(x: x, y: 100), now: now); #expect(said == again, "\(what) \(now)") }
}
