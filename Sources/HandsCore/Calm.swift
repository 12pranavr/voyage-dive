import CoreGraphics
import Foundation

/// Tells when the window in front has come to rest after a step, from nothing but the list of what changed where and when.
public enum Calm {
    /// What was different in one picture from the one before it: places on the screen in points, and the time in seconds since the Mac started.
    public struct Change: Equatable, Sendable { public let at: Double, parts: [CGRect]; public init(at: Double, parts: [CGRect]) { self.at = at; self.parts = parts } }
    public struct Rest: Equatable, Sendable { public let changed, still: Bool; public init(changed: Bool, still: Bool) { self.changed = changed; self.still = still } }

    /// `same`: how long something may go on in one place, such as a video or a spinner, before it counts as rest. Where it fills most of the window it could be scrolling, which ends by itself.
    public static let same = 0.4, sameAll = 0.8

    /// Nil as long as it is worth to wait. `loading`: the browser says that its page is not there yet.
    public static func judge(_ all: [Change], window: CGRect, since: Double, now: Double, quiet: Double = 0.15, first: Double = 0.5, most: Double = 2.6, loading: Bool = false) -> Rest? {
        let size = window.width * window.height, tiny = min(2600, size * 0.02)
        func here(_ c: Change) -> [CGRect] { c.parts.map { $0.intersection(window) }.filter { !$0.isNull && $0.width > 0 && $0.height > 0 } }
        func area(_ r: [CGRect]) -> Double { r.reduce(0) { $0 + $1.width * $1.height } }
        // What was moving all the time before the step, such as a video, is no answer to it.
        let before = all.filter { $0.at <= since && $0.at > since - 1 }, busy = before.count >= 3 && since - (before.last?.at ?? 0) < 0.35 ? Ground(before.flatMap(here)) : Ground([])
        var ground = Ground([]), last: Double?, news = 0.0, small = false, times: [Double] = []
        for c in all where c.at > since {
            let r = here(c).filter { busy.outside($0) > 0.1 }, a = area(r)
            if a <= 0 { continue }
            // A blinking cursor or a clock: something happened, but nothing moves.
            if a <= tiny { small = true; continue }
            last = c.at; times.append(c.at)
            if r.reduce(0, { $0 + $1.width * $1.height * ground.outside($1) }) > max(tiny, a * 0.25) { news = c.at }
            ground.add(r)
        }
        let over = now - since >= most
        guard let last else {
            if now - since >= first, !loading || over { return Rest(changed: small, still: !loading) }
            return over ? Rest(changed: small, still: false) : nil
        }
        // It goes on and on, but for a while nowhere else.
        let long = area(ground.parts) > 0.6 * size ? sameAll : same, goes = now - news >= long && times.filter { $0 > now - long }.count > 2
        let rests = now - last >= quiet || goes
        if rests, !loading { return Rest(changed: true, still: true) }
        return over ? Rest(changed: true, still: false) : nil
    }

    /// The places something happened in so far, without counting any of them twice.
    struct Ground {
        private(set) var parts: [CGRect] = []
        init(_ r: [CGRect]) { add(r) }
        mutating func add(_ r: [CGRect]) { for x in r { parts += Self.left(of: x, without: parts) } }
        /// How much of a place is new, from 0 to 1.
        func outside(_ r: CGRect) -> Double { let all = r.width * r.height; return all > 0 ? Self.left(of: r, without: parts).reduce(0) { $0 + $1.width * $1.height } / all : 0 }
        private static func left(of r: CGRect, without parts: [CGRect]) -> [CGRect] {
            var rest = [r]
            for p in parts where p.intersects(r) {
                rest = rest.flatMap { x -> [CGRect] in
                    let i = x.intersection(p)
                    guard !i.isNull, i.width > 0, i.height > 0 else { return [x] }
                    return [CGRect(x: x.minX, y: x.minY, width: x.width, height: i.minY - x.minY), CGRect(x: x.minX, y: i.maxY, width: x.width, height: x.maxY - i.maxY),
                            CGRect(x: x.minX, y: i.minY, width: i.minX - x.minX, height: i.height), CGRect(x: i.maxX, y: i.minY, width: x.maxX - i.maxX, height: i.height)].filter { $0.width > 0.01 && $0.height > 0.01 }
                }
                if rest.isEmpty { break }
            }
            return rest
        }
    }
}

/// Compares each picture with the one before it, in squares of eight dots. It keeps one small picture and says nothing about what is in it.
public struct Differ: Sendable {
    private var old: [UInt8] = [], width = 0, height = 0
    public init() {}
    /// The parts that are different now, on the screen. Nil for the first picture. Squares next to each other in a row are one part, and equal rows below each other too.
    public mutating func parts(_ p: Dots, area: CGRect) -> [CGRect]? {
        let w = p.width, h = p.height, row = w * 4, fresh = w != width || h != height
        if fresh { old = [UInt8](repeating: 0, count: row * h); width = w; height = h }
        var runs: [(y: Int, from: Int, to: Int)] = []
        old.withUnsafeMutableBytes { o in
            let o = o.baseAddress!
            if !fresh {
                for by in stride(from: 0, to: h, by: 8) {
                    var open = -1
                    for bx in stride(from: 0, to: w, by: 8) {
                        var sum: UInt32 = 0
                        for y in by..<min(h, by + 8) {
                            if bx + 8 <= w {
                                let a = (p.base + y * p.row + bx * 4).loadUnaligned(as: SIMD32<UInt8>.self), b = (o + y * row + bx * 4).loadUnaligned(as: SIMD32<UInt8>.self)
                                sum += UInt32(SIMD32<UInt16>(truncatingIfNeeded: pointwiseMax(a, b) &- pointwiseMin(a, b)).wrappedSum())
                            } else { for i in bx * 4..<row { sum += UInt32(abs(Int((p.base + y * p.row + i).load(as: UInt8.self)) - Int((o + y * row + i).load(as: UInt8.self)))) } }
                        }
                        if sum > 300 { if open < 0 { open = bx } } else if open >= 0 { runs.append((by, open, bx)); open = -1 }
                    }
                    if open >= 0 { runs.append((by, open, w)) }
                }
            }
            for y in 0..<h { memcpy(o + y * row, p.base + y * p.row, row) }
        }
        if fresh { return nil }
        let sx = area.width / Double(w), sy = area.height / Double(h)
        var out: [(from: Int, to: Int, y0: Int, y1: Int)] = []
        for r in runs {
            if let i = out.lastIndex(where: { $0.y1 == r.y && $0.from == r.from && $0.to == r.to }) { out[i].y1 = r.y + 8 } else { out.append((r.from, r.to, r.y, r.y + 8)) }
        }
        return out.map { CGRect(x: area.minX + Double($0.from) * sx, y: area.minY + Double($0.y0) * sy, width: Double($0.to - $0.from) * sx, height: Double(min(h, $0.y1) - $0.y0) * sy) }
    }
}
