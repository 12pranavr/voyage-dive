import CoreGraphics
import Foundation
import Testing
@testable import HandsCore

private let window = CGRect(x: 100, y: 50, width: 1200, height: 800), page = CGRect(x: 100, y: 130, width: 1200, height: 720)
/// Changes at so many milliseconds after the step.
private func at(_ ms: [Int], _ r: CGRect...) -> [Calm.Change] { ms.map { Calm.Change(at: 50 + Double($0) / 1000, parts: r) } }
private func every(_ step: Int, from: Int, to: Int, _ r: CGRect) -> [Calm.Change] { at(Array(stride(from: from, to: to, by: step)), r) }
/// What it answers and when, looked at every 10 ms the way the app does, knowing only what was there by then.
private func ask(_ all: [Calm.Change], loadedAt: Int = 0) -> (ms: Int, Calm.Rest) {
    let all = all.sorted { $0.at < $1.at }
    for ms in stride(from: 0, to: 5000, by: 10) {
        let now = 50 + Double(ms) / 1000
        if let r = Calm.judge(all.filter { $0.at <= now }, window: window, since: 50, now: now, loading: ms < loadedAt) { return (ms, r) }
    }
    return (-1, Calm.Rest(changed: false, still: false))
}
private let settled = Calm.Rest(changed: true, still: true), nothing = Calm.Rest(changed: false, still: true)

@Test func itAnswersAsSoonAsTheWindowRests() {
    let one = ask(at([60], page))
    #expect(one.1 == settled && (210...220).contains(one.0), "\(one)")
    // A page that builds up piece by piece.
    let load = ask((0..<6).map { at([80 + $0 * 90], CGRect(x: 100, y: 130 + Double($0) * 120, width: 1200, height: 120))[0] })
    #expect(load.1 == settled && (680...690).contains(load.0), "\(load)")
    #expect(ask([]) == (500, nothing))
    // Something in another window, or before the step, is not meant.
    #expect(ask(at([60, 90], CGRect(x: 1320, y: 60, width: 200, height: 600))) == (500, nothing) && ask(at([-300], page)) == (500, nothing))
}

@Test func smallThingsAndVideosDoNotHoldItUp() {
    let cursor = CGRect(x: 300, y: 300, width: 25, height: 25), clock = CGRect(x: 1200, y: 60, width: 75, height: 25), video = CGRect(x: 200, y: 200, width: 640, height: 360), spinner = CGRect(x: 600, y: 400, width: 75, height: 75)
    // A cursor that blinks on: nothing moves, but a click that only set the cursor did something.
    let blink = ask(every(530, from: 40, to: 3000, cursor) + every(1000, from: 200, to: 3000, clock))
    #expect(blink.0 == 500 && blink.1 == settled)
    #expect(ask(every(530, from: 40, to: 3000, cursor) + at([120], page)).0 < 290)
    // A video that was already going says nothing about the step. One that starts with it is rest after 400 ms.
    #expect(ask(every(33, from: -1500, to: 3000, video)) == (500, nothing))
    let with = ask(every(33, from: -1500, to: 3000, video) + at([150], CGRect(x: 900, y: 200, width: 300, height: 500)))
    #expect(with.1 == settled && (300...310).contains(with.0), "\(with)")
    let starts = ask(every(33, from: 100, to: 3000, video))
    #expect(starts.1 == settled && (500...520).contains(starts.0), "\(starts)")
    let waits = ask(at([50], page) + every(16, from: 80, to: 3000, spinner))
    #expect(waits.1 == settled && waits.0 < 900, "\(waits)")
    // Scrolling moves the whole page for a while, and then it is over.
    let scroll = ask(every(16, from: 40, to: 600, page))
    #expect(scroll.1 == settled && (735...760).contains(scroll.0), "\(scroll)")
}

@Test func itNeverWaitsLongerThanAsked() {
    // Things that keep popping up in new places.
    let pops = ask((0..<60).map { at([$0 * 70], CGRect(x: 100 + Double($0 * 211 % 1100), y: 60 + Double($0 * 167 % 700), width: 100, height: 100))[0] })
    #expect(pops.0 == 2600 && pops.1 == Calm.Rest(changed: true, still: false), "\(pops)")
    // A browser that says its page is still loading: a white window is no page yet.
    let slow = ask(at([90], page) + at([900], page), loadedAt: 950)
    #expect(slow.1 == settled && (1050...1060).contains(slow.0), "\(slow)")
    #expect(ask(at([90], page), loadedAt: 9000) == (2600, Calm.Rest(changed: true, still: false)))
    #expect(ask([], loadedAt: 1200) == (1200, nothing) && ask([], loadedAt: 9000) == (2600, Calm.Rest(changed: false, still: false)))
}

@Test func theDifferFindsWhatChanged() {
    let w = 480, h = 312, area = CGRect(x: 0, y: 0, width: 1512, height: 982)
    var d = Differ(), dots = [UInt8](repeating: 30, count: w * h * 4)
    func parts() -> [CGRect]? { dots.withUnsafeBytes { d.parts(Dots($0.baseAddress!, width: w, height: h, row: w * 4), area: area) } }
    func paint(_ x: Range<Int>, _ y: Range<Int>, _ v: UInt8) { for j in y { for i in x { for c in 0..<3 { dots[(j * w + i) * 4 + c] = v } } } }
    #expect(parts() == nil && parts() == [])
    paint(80..<160, 40..<80, 200)
    let one = parts() ?? []
    #expect(one.count == 1 && abs(one[0].minX - 252) < 1 && abs(one[0].width - 252) < 1 && abs(one[0].height - 126) < 1, "\(one)")
    // One dot that gets a little brighter is nothing, a cursor is one small square, and the last squares at the edge count too.
    paint(10..<11, 10..<11, 40); #expect(parts() == [])
    paint(301..<302, 200..<206, 250); #expect(parts()?.count == 1)
    paint(470..<480, 304..<312, 250); #expect(parts()?.count == 1)
}
