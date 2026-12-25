import CoreGraphics
import Foundation
import Testing
@testable import HandsCore

/// A made-up page: dark, with things painted on it in points from the top left. `k` is how many dots a point has in the picture.
private func page(_ w: Int = 400, _ h: Int = 260, k: Double = 1, back: (Double, Double, Double) = (15, 23, 42), _ paint: (CGContext) -> Void) -> CGImage {
    let c = CGContext(data: nil, width: Int(Double(w) * k), height: Int(Double(h) * k), bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
    c.translateBy(x: 0, y: Double(h) * k); c.scaleBy(x: k, y: -k)
    color(c, back); c.fill(CGRect(x: 0, y: 0, width: w, height: h)); paint(c)
    return c.makeImage()!
}
private func color(_ c: CGContext, _ v: (Double, Double, Double)) { c.setFillColor(CGColor(srgbRed: v.0 / 255, green: v.1 / 255, blue: v.2 / 255, alpha: 1)) }
private let blue = (37.0, 99.0, 235.0), cell = (30.0, 41.0, 59.0)
private func box(_ c: CGContext, _ r: CGRect, _ v: (Double, Double, Double) = blue) { color(c, v); c.fill(r) }
private func ball(_ c: CGContext, _ r: CGRect, _ v: (Double, Double, Double) = blue) { color(c, v); c.fillEllipse(in: r) }
/// Letters of a kind: upright and flat strokes.
private func letters(_ c: CGContext, _ x: Double, _ y: Double, _ n: Int, _ v: (Double, Double, Double)) { for i in 0..<n { let x = x + Double(i) * 8; box(c, CGRect(x: x, y: y, width: 1.6, height: 11), v); box(c, CGRect(x: x, y: y + Double(i % 3) * 5, width: 6, height: 1.6), v) } }
private func area(_ i: CGImage, _ k: Double = 1) -> CGRect { CGRect(x: 100, y: 50, width: Double(i.width) / k, height: Double(i.height) / k) }
private func learned(_ i: CGImage, _ x: Double, _ y: Double, k: Double = 1) -> (look: Spots.Look, rect: CGRect)? { Dots.of(i) { Spots.learn($0, at: CGPoint(x: 100 + x, y: 50 + y), area: area(i, k)) } ?? nil }
private func found(_ look: Spots.Look, _ i: CGImage, k: Double = 1) -> [CGRect] { Dots.of(i) { Spots.find(look, in: $0, area: area(i, k)) } ?? [] }
private func near(_ a: CGRect, _ x: Double, _ y: Double, _ give: Double = 1.6) -> Bool { abs(a.midX - 100 - x) <= give && abs(a.midY - 50 - y) <= give }

@Test func theFinderSeesOnlyTheThingItLearned() throws {
    let first = page { c in for x in 0..<8 { for y in 0..<5 { box(c, CGRect(x: 10 + x * 24, y: 10 + y * 24, width: 20, height: 20), cell) } }; box(c, CGRect(x: 58, y: 34, width: 20, height: 20)) }
    let l = try #require(learned(first, 68, 44))
    #expect(near(l.rect, 68, 44) && abs(l.look.size.width - 20) < 1.5 && l.look.fill > 0.97)
    // Other blue things: a chart, a wide button with words, blue writing, a frame, a ball of that size, a button of just that size with something on it, another blue.
    let busy = page { c in
        for (i, h) in [70.0, 110, 48, 95].enumerated() { box(c, CGRect(x: 220 + Double(i) * 26, y: 130 - h, width: 20, height: h)) }
        box(c, CGRect(x: 220, y: 150, width: 90, height: 28)); letters(c, 235, 158, 7, (255, 255, 255))
        letters(c, 20, 200, 20, blue)
        box(c, CGRect(x: 320, y: 150, width: 20, height: 20)); box(c, CGRect(x: 323, y: 153, width: 14, height: 14), (15, 23, 42))
        ball(c, CGRect(x: 350, y: 150, width: 20, height: 20))
        box(c, CGRect(x: 320, y: 190, width: 20, height: 20)); letters(c, 322, 194, 2, (255, 255, 255))
        box(c, CGRect(x: 350, y: 190, width: 20, height: 20), (59, 130, 246))
        box(c, CGRect(x: 130, y: 82, width: 20, height: 20))
    }
    let hits = found(l.look, busy)
    #expect(hits.count == 1 && near(hits[0], 140, 92), "\(hits)")
    #expect(found(l.look, page { _ in }).isEmpty)
    // Two at once, and one that touches the edge of the picture.
    let two = page { c in box(c, CGRect(x: 0, y: 0, width: 20, height: 20)); box(c, CGRect(x: 200, y: 100, width: 20, height: 20)) }
    #expect(found(l.look, two).count == 2)
}

@Test func smallAndRoundThingsInASmallPicture() throws {
    // A square of 10 points in a picture of 0.9 dots for a point, and at half places.
    let small = page { c in box(c, CGRect(x: 100, y: 60, width: 10, height: 10)) }, s = try #require(learned(small, 105, 65))
    for (x, y) in [(40.0, 40.0), (60.4, 71.3), (201.7, 99.5), (333.3, 200.8)] {
        let hits = found(s.look, page(k: 0.9) { c in box(c, CGRect(x: x, y: y, width: 10, height: 10)) }, k: 0.9)
        #expect(hits.count == 1 && near(hits[0], x + 5, y + 5), "\(x) \(y) \(hits)")
    }
    // A ball, looked for in a picture of half the size. A square of that size is no ball.
    let round = page { c in ball(c, CGRect(x: 100, y: 60, width: 44, height: 44), (220, 38, 38)) }, b = try #require(learned(round, 122, 82))
    #expect(abs(b.look.fill - 0.785) < 0.04)
    let hits = found(b.look, page(k: 0.5) { c in ball(c, CGRect(x: 31, y: 41, width: 44, height: 44), (220, 38, 38)); box(c, CGRect(x: 200, y: 41, width: 44, height: 44), (220, 38, 38)) }, k: 0.5)
    #expect(hits.count == 1 && near(hits[0], 53, 63), "\(hits)")
}

@Test func whatCannotBeToldApartIsRefused() {
    let p = page { c in
        letters(c, 20, 20, 8, blue)                                                                     // writing
        box(c, CGRect(x: 100, y: 20, width: 60, height: 24)); letters(c, 108, 26, 6, (255, 255, 255))   // a button with a word on it
        for i in 0..<100 { box(c, CGRect(x: 200 + Double(i), y: 20, width: 1, height: 60), (Double(20 + i * 2), 60, 120)) }     // a soft shade
        box(c, CGRect(x: 0, y: 100, width: 390, height: 60), cell)                                      // a wide band
        box(c, CGRect(x: 380, y: 180, width: 20, height: 20))                                           // cut off by the edge
    }
    for (x, y) in [(21.0, 25.0), (130, 32), (250, 50), (200, 130), (390, 190), (300, 230), (-20, 10), (500, 10)] { #expect(learned(p, x, y) == nil, "\(x) \(y)") }
    // Hardly another colour than what is around it, but with an edge: that is enough. A little beside it also counts.
    let faint = page(back: (240, 240, 240)) { c in box(c, CGRect(x: 100, y: 100, width: 30, height: 30), (226, 232, 240)); box(c, CGRect(x: 200, y: 100, width: 30, height: 30), blue) }
    #expect(learned(faint, 115, 115) != nil && learned(faint, 196, 115).map { near($0.rect, 215, 115) } == true)
}

/// Pictures come every 8 ms and are 20 ms old, a press shows 30 ms later. `world` says what is there, given the presses so far.
private func played(_ seconds: Double, most: Int = 0, asked: CGPoint = .zero, refuse: String? = nil, _ world: (Double, [(p: CGPoint, at: Double)]) -> [CGRect]) -> (why: String, presses: [(p: CGPoint, at: Double)], ms: Int) {
    var r = Reflex(start: 100, seconds: seconds, most: most, asked: asked), presses: [(p: CGPoint, at: Double)] = [], t = 100.0
    while t < 100 + seconds + 10 {
        t += 0.008
        let made = t - 0.02, before = presses.filter { $0.at <= made - 0.03 }
        switch r.see(world(made, before), at: made, now: t) {
        case .wait: break
        case .press(let b): let p = CGPoint(x: b.midX, y: b.midY); presses.append((p, t)); r.pressed(b, now: t)
        case .end(let why): return (why, presses, r.ms)
        }
    }
    return ("never", presses, r.ms)
}
private func square(_ n: Int) -> CGRect { CGRect(x: 10 + n % 16 * 24, y: 10 + n / 16 * 24, width: 20, height: 20) }

@Test func aNewSquareIsPressedOnceAndAtOnce() {
    // The grid: a hit moves the square, a miss counts against it.
    let order = (0..<400).map { ($0 * 97 + 31) % 256 }
    let (why, presses, ms) = played(20) { _, done in [square(order[done.count])] }
    #expect(why == "the time is over" && presses.count > 300 && ms < 30, "\(why) \(presses.count) \(ms)")
    for (i, p) in presses.enumerated() { #expect(square(order[i]).contains(p.p), "press \(i)") }
    let some = played(20, most: 7) { _, done in [square(order[done.count])] }
    #expect(some.why == "that was all, 7 times" && some.presses.count == 7)
}

@Test func theSameSquareTwiceInARowIsPressedAgainOnlyLater() {
    // Without a picture in which it is gone only the time tells: 200 ms.
    let (_, presses, _) = played(3, most: 3) { _, done in [square([5, 5, 9][min(2, done.count)])] }
    #expect(presses.count == 3 && presses[1].at - presses[0].at > 0.2 && presses[1].at - presses[0].at < 0.26 && presses[2].at - presses[1].at < 0.08, "\(presses.map(\.at))")
    // Gone for a moment: at once.
    let again = played(3, most: 2) { t, done in done.isEmpty ? [square(5)] : t - done[0].at < 0.06 ? [] : [square(5)] }
    #expect(again.presses.count == 2 && again.presses[1].at - again.presses[0].at < 0.12)
}

@Test func whatDoesNotReactIsLeftAlone() {
    let dead = played(20) { _, _ in [square(5)] }
    #expect(dead.why == "it does not react to my clicks" && dead.presses.count == 3)
    // Many of them: three clicks as well, not one on each.
    let many = played(20) { _, _ in (0..<12).map { square($0 * 3) } }
    #expect(many.why == "it does not react to my clicks" && many.presses.count == 3)
    // One that only looks like it stands beside the real one, which comes back 0.3 s after each hit. The real one goes first. The other gets a few clicks at most.
    var hits = 0
    let beside = played(20, asked: CGPoint(x: 35, y: 20)) { t, done in
        let good = done.filter { !square(200).contains($0.p) }; hits = good.count
        return [square(200)] + (good.last.map { t - $0.at < 0.3 } == true ? [] : [square(1 + good.count % 100)])
    }
    #expect(square(1).contains(beside.presses[0].p) && beside.presses.count - hits <= 3 && hits > 45 && beside.why == "the time is over", "\(beside.why) \(beside.presses.count) \(hits)")
    // Thirty of them, and each goes away after its click: all get theirs, the first soon and the rest one right after the other.
    let wrap = played(20, asked: CGPoint(x: 20, y: 20)) { _, done in (0..<30).map { square($0 * 2) }.filter { s in !done.contains { s.contains($0.p) } } }
    #expect(wrap.presses.count == 30 && wrap.presses[0].at < 100.05 && wrap.presses[29].at < 104, "\(wrap.why) \(wrap.presses.count)")
    let none = played(20) { _, _ in [] }
    #expect(none.why == "there was nothing to press for 5 seconds" && none.presses.isEmpty)
}

@Test func twoAtOnceAndThingsThatMove() {
    // Each hit moves one of two squares. They go one after the other, and no other place is ever pressed.
    let two = played(6, most: 60) { _, done in
        var there = [0, 1], next = 2
        for d in done { if let i = there.firstIndex(where: { square($0 * 7 % 256).contains(d.p) }) { there[i] = next; next += 1 } }
        return there.map { square($0 * 7 % 256) }
    }
    #expect(two.presses.count == 60 && two.why == "that was all, 60 times" && two.presses[59].at < 105, "\(two.why) \(two.presses.count)")
    #expect((0..<59).allSatisfy { !two.presses[$0 + 1].p.equalTo(two.presses[$0].p) })
    // A ball that rolls on for 80 ms after it was hit gets one click for that, not five.
    func ball(_ t: Double, _ n: Int) -> CGRect { CGRect(x: 40 + (t - 100) * 300 + Double(n) * 90, y: 60, width: 30, height: 30) }
    let rolls = played(3, most: 6) { t, done in done.last.map { t - $0.at < 0.08 } == true ? [ball(t, done.count - 1)] : [ball(t, done.count)] }
    #expect(rolls.presses.count == 6)
    for (a, b) in zip(rolls.presses, rolls.presses.dropFirst()) { #expect(b.at - a.at > 0.08) }
}

@Test func anOldPictureNeverLeadsToAPress() {
    var r = Reflex(start: 0, seconds: 60, asked: .zero)
    #expect(r.see([square(1)], at: 1, now: 1.02) == .press(square(1)))
    r.pressed(square(1), now: 1.03)
    // Made before the press: also when the thing is missing in it, that says nothing about the press.
    #expect(r.see([square(1)], at: 1.01, now: 1.035) == .wait && r.see([square(1)], at: 1.02, now: 1.04) == .wait)
    // Older than one that was already seen.
    #expect(r.see([square(1)], at: 1.05, now: 1.06) == .wait && r.see([], at: 1.04, now: 1.07) == .wait)
    // Made after it, and gone. Then it may come back.
    #expect(r.see([], at: 1.06, now: 1.08) == .wait && r.see([square(1)], at: 1.07, now: 1.09) == .press(square(1)))
    // Nothing on the screen changes, so no pictures come: after 200 ms it counts again.
    r.pressed(square(1), now: 1.1)
    #expect(r.quiet(now: 1.2) == .wait && r.quiet(now: 1.3) == .wait && r.quiet(now: 1.36) == .press(square(1)))
    // A picture that took long is still looked at.
    r.pressed(square(1), now: 1.37)
    #expect(r.quiet(now: 1.5) == .wait && r.see([square(2)], at: 1.4, now: 1.51) == .press(square(2)))
}

private final class World: @unchecked Sendable { var now = 5.0, shown = [square(3)], checks: [CGPoint] = [], presses: [CGPoint] = [], pictures = 0 }

@Test func nothingIsPressedWithoutTheCheckRightBefore() async {
    // The check takes 12 ms. In the first case the thing goes away in that time, so nothing is pressed.
    for leaves in [true, false] {
        let w = World(); var r = Reflex(start: 5, seconds: 60, most: 1, asked: .zero)
        let why = await r.run(clock: { w.now }, picture: { wait in w.now += wait ? 0.01 : 0; w.pictures += 1; return (w.shown, w.now) },
                              check: { p in w.checks.append(p); w.now += 0.012; if leaves { w.shown = [] }; return nil }, press: { w.presses.append($0); return true }, told: { _ in })
        #expect(why == (leaves ? "there was nothing to press for 5 seconds" : "that was all, 1 times") && w.presses.count == (leaves ? 0 : 1) && w.checks.count == 1)
    }
    // A check that says no ends it, and nothing was pressed.
    let w = World(); var r = Reflex(start: 5, seconds: 60, asked: .zero)
    let why = await r.run(clock: { w.now }, picture: { _ in w.now += 0.01; return (w.shown, w.now) }, check: { _ in "“Send” needs the owner" }, press: { w.presses.append($0); return true }, told: { _ in })
    #expect(why == "“Send” needs the owner" && w.presses.isEmpty)
    // The thing moved on to another place while it was checked: that place is checked too.
    let m = World(); var g = Reflex(start: 5, seconds: 60, most: 1, asked: .zero)
    _ = await g.run(clock: { m.now }, picture: { _ in m.now += 0.01; return (m.shown, m.now) }, check: { p in m.checks.append(p); m.shown = [square(9)]; return nil }, press: { m.presses.append($0); return true }, told: { _ in })
    #expect(m.checks.count == 2 && m.presses.count == 1 && square(9).contains(m.presses[0]))
    // The owner took over between the check and the press.
    let o = World(); var s = Reflex(start: 5, seconds: 60, asked: .zero), told = 0
    _ = await s.run(clock: { o.now }, picture: { _ in o.now += 0.01; return (o.shown, o.now) }, check: { _ in nil }, press: { _ in false }, told: { _ in told += 1 })
    #expect(told == 0 && s.presses == 0)
}
