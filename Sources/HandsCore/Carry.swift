import CoreGraphics
import Foundation

/// How the hand carries something: how long it holds it first, the places on the way with a pause after each, and how long it stays at the goal before it lets go. All times in milliseconds.
public struct Carry: Equatable, Sendable {
    public let from: CGPoint, way: [CGPoint], hold, pause, rest: Int
    /// Time on top at the goal for a thing that macOS itself carries, because the place there hears of it a little later.
    public let more: Int

    /// Files, other windows and held keys need their time: folders open by themselves, and a window has to come up under the pointer.
    public static func slow(from a: CGPoint, to b: CGPoint) -> Carry { Carry(from: a, way: spots(a, b, 24) { $0 }, hold: 120, pause: 14, rest: 160, more: 0) }

    /// Inside one window, about as quick as a sure hand. It starts and arrives gently: an app takes it for a drag only after three to ten points and often counts from there, and a list makes room while the last steps are close together. Some lists look only every 50 ms where the pointer is, so it stays a little longer than that.
    public static func quick(from a: CGPoint, to b: CGPoint) -> Carry {
        Carry(from: a, way: spots(a, b, min(16, 8 + Int(hypot(b.x - a.x, b.y - a.y) / 100))) { $0 * $0 * (3 - 2 * $0) }, hold: 50, pause: 8, rest: 60, more: 100)
    }

    /// Which of the two it is. `one`: both ends are in the same window. `again`: the same drag once more, so the quick way did not do it.
    public static func fitting(from a: CGPoint, to b: CGPoint, bundle: String, one: Bool, held: Bool, again: Bool) -> Carry {
        one && !held && !again && bundle != "com.apple.finder" ? quick(from: a, to: b) : slow(from: a, to: b)
    }

    private static func spots(_ a: CGPoint, _ b: CGPoint, _ n: Int, _ pace: (Double) -> Double) -> [CGPoint] {
        (1...n).map { if $0 == n { return b }; let t = pace(Double($0) / Double(n)); return CGPoint(x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t) }
    }

    public enum Grip: Sendable { case down, move, up }

    /// Does it with the given hand. `ok` has the last word before every step. `carried` tells whether macOS has taken the thing over.
    /// Whatever happens, the button comes up again. After a stop it does so back where it went down, because half way there may be a bin.
    public func play(ok: () throws -> Void, carried: () async -> Bool, sleep: (Int) async throws -> Void, _ hand: (Grip, CGPoint) throws -> Void) async throws {
        try hand(.down, from)
        do {
            try await sleep(hold)
            for p in way { try ok(); try hand(.move, p); try await sleep(pause) }
            try await sleep(rest)
            if more > 0, await carried() { try await sleep(more) }
            try ok()
            try hand(.up, way.last ?? from)
        } catch {
            // The thing goes back first, and what is under it gets a moment to notice. A stopped task cannot sleep, so another one does.
            try? hand(.move, from)
            await Task.detached { try? await Task.sleep(nanoseconds: 30_000_000) }.value
            try? hand(.up, from)
            throw error
        }
    }
}

/// What was dragged last. The same thing from the same place a moment later means that the first time did not do it.
public struct Dragged: Sendable {
    private var what = "", from = CGPoint.zero, at = -Double.infinity
    public init() {}
    public mutating func again(_ what: String, _ p: CGPoint, now: Double) -> Bool {
        defer { (self.what, from, at) = (what, p, now) }
        return what == self.what && hypot(p.x - from.x, p.y - from.y) < 12 && now - at < 60
    }
}
