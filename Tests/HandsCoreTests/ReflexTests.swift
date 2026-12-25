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
    #expect(square(1).contains(beside.presses[0].p) && beside.presses.count == hits && hits > 45 && beside.why == "the time is over", "\(beside.why) \(beside.presses.count) \(hits)")
    // When the real one stays away for two seconds the other gets one click, and the game goes on.
    let slow = played(20, asked: CGPoint(x: 35, y: 20)) { t, done in
        let good = done.filter { !square(200).contains($0.p) }; hits = good.count
        return [square(200)] + (good.last.map { t - $0.at < 2 } == true ? [] : [square(1 + good.count % 100)])
    }
    #expect(slow.presses.count == hits + 1 && hits >= 9 && slow.why == "the time is over", "\(slow.why) \(slow.presses.count) \(hits)")
    // A button that only gets darker while it is pressed, for 100 ms, and two of them.
    for n in [1, 2] {
        let dark = played(20, asked: CGPoint(x: 20, y: 20)) { t, done in (0..<n).map { square($0 * 8) }.filter { b in done.last { b.contains($0.p) }.map { t - $0.at > 0.1 } ?? true } }
        #expect(dark.why == "it does not react to my clicks" && dark.presses.count <= 3 + n, "\(dark.why) \(dark.presses.count)")
    }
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

/// A screen that is not there. Its clock only goes on when somebody waits for a picture or for a look.
private final class World: Ground, @unchecked Sendable {
    var now = 5.0, pointer = CGPoint(x: 200, y: 200), shown = [square(3)], over: String?, checks: [CGPoint] = [], presses: [(p: CGPoint, at: Double)] = [], moves: [(p: CGPoint, at: Double)] = [], asked = 0.0, told = 0
    /// What a picture shows, when it is not always the same. `says`: what the look finds, `takes`: how long it needs, `during`: what happens meanwhile.
    var world: ((Double) -> [CGRect])?, says: String?, takes = 0.012, during: (() -> Void)?, may = true
    func picture(_ wait: Double) async -> (found: [CGRect], at: Double)? { now += min(wait, 0.008); return (world?(now - 0.02) ?? shown, now - 0.02) }
    func check(_ p: CGPoint) { checks.append(p); asked = now }
    func verdict() async -> String? { now = max(now, asked + takes); during?(); return says }
    func move(_ p: CGPoint) { pointer = p; moves.append((p, now)) }
    func press(_ p: CGPoint) async -> Bool { if may { presses.append((p, now)) }; return may }
    func told(_: Reflex) { told += 1 }
}
private func run(_ w: World, most: Int = 0, seconds: Double = 60) async -> String { var r = Reflex(start: w.now, seconds: seconds, most: most, asked: .zero); return await r.run(w) }

@Test func nothingIsPressedWithoutTheLookRightBefore() async {
    // It goes away while macOS is asked: nothing is pressed.
    let gone = World(); gone.during = { gone.shown = [] }
    #expect(await run(gone) == "there was nothing to press for 5 seconds" && gone.presses.isEmpty && gone.checks.count == 1)
    // The look says no: that ends it, and nothing was pressed.
    let no = World(); no.says = "“Send” needs the owner's own yes"
    #expect(await run(no) == no.says! && no.presses.isEmpty)
    // The thing went on to another place meanwhile: that place is looked at too, and only a point that passed is pressed.
    let on = World(); on.during = { on.shown = [square(9)] }
    #expect(await run(on, most: 1) == "that was all, 1 times" && on.checks.count == 2 && on.presses.count == 1 && on.presses[0].p == on.checks[1] && square(9).contains(on.presses[0].p))
    // The owner takes over between the look and the press, or on the way there.
    let late = World(); late.may = false; late.during = { late.over = "the owner pressed Escape" }
    #expect(await run(late) == "the owner pressed Escape" && late.presses.isEmpty && late.told == 0)
    let early = World(); early.world = { t in if t > 5.02 { early.over = "the owner clicked" }; return [square(250)] }
    #expect(await run(early) == "the owner clicked" && early.presses.isEmpty)
}

@Test func theHandGlidesAndFollows() async throws {
    // About 90 ms for 470 points, in small steps that never jump.
    let far = World(); far.pointer = CGPoint(x: 490, y: 20); far.shown = [square(0)]
    _ = await run(far, most: 1)
    let press = try #require(far.presses.first), way = far.moves.map(\.p.x), took = press.at - far.moves[0].at
    #expect(way.count >= 8 && took > 0.08 && took < 0.12 && zip([490] + way, way).allSatisfy { $0 - $1 >= -0.01 && $0 - $1 < 130 }, "\(way.count) \(took) \(way)")
    // Something that rolls 300 points a second is met where it is, not where it was: the pictures are 20 ms old. After a hit it goes on in the next lane.
    let ball = World()
    func lane(_ t: Double) -> CGRect { CGRect(x: 40 + (t - 5) * 300, y: 20 + Double(ball.presses.filter { $0.at < t }.count) * 50, width: 30, height: 30) }
    ball.world = { t in [lane(t)] }
    _ = await run(ball, most: 4)
    #expect(ball.presses.count == 4 && ball.presses.allSatisfy { lane($0.at).contains($0.p) }, "\(ball.presses.map { ($0.p, lane($0.at)) })")
    // The grid at a normal pace: the look and the way go side by side.
    let grid = World(); grid.world = { t in [square(grid.presses.filter { $0.at < t - 0.012 }.count * 97 % 256)] }
    _ = await run(grid, seconds: 60)
    let hits = grid.presses.enumerated().filter { square($0.offset * 97 % 256).contains($0.element.p) }.count
    #expect(hits == grid.presses.count && hits > 400, "\(hits) of \(grid.presses.count)")
}

/// Whether the reflex leaves a thing alone: what Claude called it, what macOS says is there, what the button around it is called, and what the box around that says.
private func leaves(_ what: String = "the blue square", _ own: Target? = nil, around: [Target] = [], _ app: String = "com.google.Chrome", _ place: Safety.Readers = .other, waiting: Bool = false, said: String = "") async -> Bool {
    await Reflex.refuses(Safety.names(what, own: own, browser: Policy.isBrowser(app), around: around), bundle: app, drafting: waiting, place: place, said: { _ in said }) != nil
}
private func b(_ label: String, _ role: String = "button") -> Target { Target(role: role, label: label) }

@Test func whatTheReflexNeverPresses() async {
    #expect(await !leaves()); #expect(await !leaves("the red ball", b("Board", "AXGroup"))); #expect(await !leaves("the green dot", b("", "AXGroup"), "com.example.chess"))
    for name in ["Send", "Delete", "Pay now", "Allow", "Install", "Buy", "Sign in", "Post", "Invia", "Löschen", "₹499"] {
        #expect(await leaves("the blue square", b(name)), "\(name)")                        // macOS says so
        #expect(await leaves("the \(name) button", b("", "AXGroup")), "\(name)")            // Claude says so
    }
    // Nothing that takes words, whatever stands around it, and nothing of a menu or of the window itself.
    for role in ["password", "field", "textarea", "search", "menuitem", "window button"] { #expect(await leaves("the blue square", b("Level 2", role)), "\(role)") }
    #expect(await leaves("the blue square", b("Level 2", "AXGroup"), around: [b("", "field")]))
}

@Test func aPressOfTheReflexIsJudgedByEverythingItDoes() async {
    // Words are waiting and macOS does not know the thing. That Claude has a name for it does not tell what it does: it could be the arrow that sends them.
    #expect(await leaves(waiting: true)); #expect(await leaves("the blue square", b("", "AXGroup"), waiting: true)); #expect(await !leaves("the blue square", b("Cell 7"), waiting: true))
    #expect(await leaves("the blue square", b("➤"), waiting: true)); #expect(await !leaves("the blue square", nil, "com.google.Chrome", .notes, waiting: true))
    // A button with two names, and a word inside a button that says more.
    #expect(await leaves("the blue square", b("Continue"), around: [b("Continue"), b("Place your order")])); #expect(await leaves("the blue square", b("now", "text"), around: [b("Buy")]))
    #expect(await !leaves("the blue square", b("Next", "text"), around: [b("Next level")]))
    // "OK" agrees to what its box says.
    for l in ["OK", "Yes", "Continue"] {
        #expect(await leaves("the blue square", b(l), said: "Delete 3 clips? This cannot be undone."), "\(l)")
        #expect(await !leaves("the blue square", b(l), said: "Level 2 is done."), "\(l)")
    }
    // With words in a box "Reply" publishes them.
    #expect(await leaves("the blue square", b("Reply"), waiting: true)); #expect(await !leaves("the blue square", b("Reply")))
    // One such click of a step is free where nobody else reads it or where it can be taken back. Something that clicks by itself does not get that.
    for (l, app, place) in [("Delete", "com.apple.Notes", .notes), ("Send", "com.google.Chrome", .ai), ("Share", "com.google.Chrome", .film), ("Reset", "com.blackmagic-design.DaVinciResolve", .other), ("Delete clips", "com.blackmagic-design.DaVinciResolve", .other)] as [(String, String, Safety.Readers)] {
        #expect(Safety.check(.click(1), target: b(l), focus: nil, bundle: app, place: place) == .allow, "\(l)"); #expect(await leaves("the blue square", b(l), app, place), "\(l)")
    }
}

@Test func whateverAsksIsLeftAloneByTheReflex() async {
    // What gets no question from the rules in some place may still be refused here, but never the other way round.
    for l in ["", "➤", "Reply", "Create post", "Play", "Next", "Empty Bin", "Share", "Save and post", "Remove from Watch later"] {
        for (app, place) in [("com.google.Chrome", .other), ("com.google.Chrome", .film), ("com.google.Chrome", .ai), ("com.apple.Notes", .notes), ("net.whatsapp.WhatsApp", .other)] as [(String, Safety.Readers)] {
            for (waiting, said) in [(true, ""), (false, "This will be lost forever.")] {
                let asks = Safety.check(.click(1), target: b(l), focus: nil, bundle: app, drafting: waiting, place: place, said: said) != .allow, left = await leaves("the blue square", b(l), app, place, waiting: waiting, said: Safety.agrees(l) ? said : "")
                #expect(!asks || left, "\(l) \(app) \(place) \(waiting)")
            }
        }
    }
}

@Test func whereTheReflexDoesNotGo() {
    let web = "com.google.Chrome"
    for (app, pages) in [("net.whatsapp.WhatsApp", []), ("com.apple.mail", []), ("com.apple.Terminal", []), ("com.apple.systempreferences", []), (web, []), (web, [nil]), (web, ["https://web.whatsapp.com/"]), (web, ["chrome://settings/privacy"]),
                         (web, ["https://www.paypal.com/checkout", "https://shop.example.com/"]), (web, ["https://web.whatsapp.com/", "https://games.example.com/"]), ("com.tinyspeck.slackmacgap", ["https://app.slack.com/client"])] as [(String, [String?])] { #expect(Reflex.stops(app, pages: pages) != nil, "\(app) \(pages)") }
    for (app, pages) in [(web, ["https://games.example.com/grid"]), (web, ["https://ads.example.com/", "http://127.0.0.1:8099/arena.html?only=clicks"]), ("com.example.chess", []), ("com.example.chess", [nil])] as [(String, [String?])] { #expect(Reflex.stops(app, pages: pages) == nil, "\(app) \(pages)") }
}

@Test func theRulesDoNotHoldUpAPress() async {
    // Reading the rules for one name takes 10 ms and more. For names that were asked about before it must take next to nothing, and the answer stays the same.
    // The best of several rounds, because other work on the Mac must not count.
    var best = Double.infinity
    for _ in 0..<10 {
        let start = ProcessInfo.processInfo.systemUptime
        for _ in 0..<40 { #expect(await !leaves("the green dot", b("cell", "text"))); #expect(await leaves("the green dot", b("Delete", "text"))) }
        best = min(best, ProcessInfo.processInfo.systemUptime - start)
    }
    #expect(best < 0.3, "\(best)")
    // What else the answer hangs on is part of the question, and no name can pass for another one with what its box says.
    #expect(await !leaves("the green dot", b("", "AXGroup"))); #expect(await leaves("the green dot", b("", "AXGroup"), waiting: true))
    #expect(await !leaves("the green dot", b("OK"), said: "Done\nOK")); #expect(await leaves("the green dot", b("OK"), said: "Delete it for good?"))
}
