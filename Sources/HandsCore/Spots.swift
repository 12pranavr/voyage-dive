import CoreGraphics
import Foundation

/// A picture in memory: four bytes for every dot, blue, green, red and one that does not count. Nothing is copied.
public struct Dots {
    public let base: UnsafeRawPointer, width: Int, height: Int, row: Int
    public init(_ base: UnsafeRawPointer, width: Int, height: Int, row: Int) { self.base = base; self.width = width; self.height = height; self.row = row }
    @inline(__always) func at(_ x: Int, _ y: Int) -> SIMD4<UInt8> { (base + y * row + x * 4).loadUnaligned(as: SIMD4<UInt8>.self) }

    /// The dots of any picture, in the same colours a stream gives.
    public static func of<T>(_ image: CGImage, _ use: (Dots) -> T) -> T? {
        let w = image.width, h = image.height
        guard let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue) else { return nil }
        c.draw(image, in: CGRect(x: 0, y: 0, width: w, height: h))
        return c.data.map { use(Dots($0, width: w, height: h, row: c.bytesPerRow)) }
    }
}

/// Finds things of one colour in a picture, quick enough for every picture of a live stream.
public enum Spots {
    /// What a thing looks like: the range of its colour, its size in points, and how much of the box around it is its own. A square fills all of it, a ball 79 %.
    public struct Look: Equatable, Sendable { public var low: SIMD4<UInt8>, high: SIMD4<UInt8>, size: CGSize, fill: Double }

    /// Dots of one colour that hang together. `gaps` are the dots inside its rows that have another colour, such as words on a button.
    struct Group { var x0, x1, y0, y1, count, gaps: Int, row: Int, end: Int }

    /// Where such things are, from the top. `area` is what the picture shows, in points.
    /// A thing with something written or drawn on it is another thing: what stands there could be "Send".
    public static func find(_ look: Look, in p: Dots, area: CGRect, most: Int = 40) -> [CGRect] {
        guard p.width > 0, p.height > 0 else { return [] }
        let sx = area.width / Double(p.width), sy = area.height / Double(p.height)
        var out: [CGRect] = []
        for g in groups(look.low, look.high, p) where out.count < most {
            let w = g.x1 - g.x0, h = g.y1 - g.y0, small = Double(min(w, h))
            // Edges are blurred when a picture is made smaller, so a dot and a half never counts.
            func near(_ size: Double, _ wanted: Double, _ dot: Double) -> Bool { size >= wanted * 0.65 - 1.5 * dot && size <= wanted * 1.5 + 1.5 * dot }
            guard w > 1, h > 1, near(Double(w) * sx, look.size.width, sx), near(Double(h) * sy, look.size.height, sy) else { continue }
            let shape = (Double(w) * sx / look.size.width) / (Double(h) * sy / look.size.height), give = 1.28 + 1.5 / small
            guard shape < give, shape > 1 / give, abs(Double(g.count) / Double(w * h) - look.fill) <= 0.12 + 1.2 / small, solid(g.count, g.gaps) else { continue }
            out.append(CGRect(x: area.minX + Double(g.x0) * sx, y: area.minY + Double(g.y0) * sy, width: Double(w) * sx, height: Double(h) * sy))
        }
        return out
    }
    private static func solid(_ count: Int, _ gaps: Int) -> Bool { Double(count) >= 0.965 * Double(count + gaps) }

    /// One pass over the picture, 16 dots at a time. Rows of dots that touch the row above belong together.
    static func groups(_ low: SIMD4<UInt8>, _ high: SIMD4<UInt8>, _ p: Dots) -> [Group] {
        struct Run { var y, from, to, up: Int32 }
        var runs: [Run] = []
        runs.reserveCapacity(2048)
        let lows = unsafeBitCast(SIMD16<UInt32>(repeating: unsafeBitCast(low, to: UInt32.self)), to: SIMD64<UInt8>.self)
        let spans = unsafeBitCast(SIMD16<UInt32>(repeating: unsafeBitCast(high &- low, to: UInt32.self)), to: SIMD64<UInt8>.self)
        let all = UInt32.max, w = p.width
        func root(_ i: Int32) -> Int32 {
            var i = i
            while runs[Int(i)].up != i { let up = runs[Int(runs[Int(i)].up)].up; runs[Int(i)].up = up; i = up }
            return i
        }
        var above = 0..<0
        for y in 0..<p.height {
            let line = p.base + y * p.row, first = runs.count
            var x = 0, open = -1
            while x + 16 <= w {
                // Taking the lower end away and looking whether the rest is small enough answers "between" with one comparison.
                let m = unsafeBitCast(((line + x * 4).loadUnaligned(as: SIMD64<UInt8>.self) &- lows) .<= spans, to: SIMD16<UInt32>.self)
                if m.max() != all { if open >= 0 { runs.append(Run(y: Int32(y), from: Int32(open), to: Int32(x), up: 0)); open = -1 } }
                else if m.min() == all { if open < 0 { open = x } }
                else { for k in 0..<16 { if m[k] == all { if open < 0 { open = x + k } } else if open >= 0 { runs.append(Run(y: Int32(y), from: Int32(open), to: Int32(x + k), up: 0)); open = -1 } } }
                x += 16
            }
            while x < w {
                let d = p.at(x, y) &- low, s = high &- low
                if d.x <= s.x, d.y <= s.y, d.z <= s.z { if open < 0 { open = x } } else if open >= 0 { runs.append(Run(y: Int32(y), from: Int32(open), to: Int32(x), up: 0)); open = -1 }
                x += 1
            }
            if open >= 0 { runs.append(Run(y: Int32(y), from: Int32(open), to: Int32(w), up: 0)) }
            var j = above.lowerBound
            for i in first..<runs.count {
                runs[i].up = Int32(i)
                while j < above.upperBound, runs[j].to <= runs[i].from { j += 1 }
                var k = j
                while k < above.upperBound, runs[k].from < runs[i].to {
                    let a = root(Int32(i)), b = root(Int32(k))
                    if a != b { runs[Int(max(a, b))].up = min(a, b) }
                    k += 1
                }
            }
            above = first..<runs.count
            // A photo full of that colour: nothing in it stands out.
            if runs.count > 60_000 { return [] }
        }
        var out: [Group] = [], place = [Int32](repeating: -1, count: runs.count)
        for i in runs.indices {
            let r = Int(root(Int32(i))), y = Int(runs[i].y), from = Int(runs[i].from), to = Int(runs[i].to)
            if place[r] < 0 { place[r] = Int32(out.count); out.append(Group(x0: from, x1: to, y0: y, y1: y + 1, count: 0, gaps: 0, row: -1, end: 0)) }
            let g = Int(place[r])
            if out[g].row == y { out[g].gaps += from - out[g].end }
            out[g].x0 = min(out[g].x0, from); out[g].x1 = max(out[g].x1, to); out[g].y1 = y + 1; out[g].count += to - from; out[g].row = y; out[g].end = to
        }
        return out
    }

    // MARK: learning

    /// What the thing at a place looks like, and where it is. Nil when nothing there is compact, of one colour and clearly set off from what is around it.
    public static func learn(_ p: Dots, at spot: CGPoint, area: CGRect) -> (look: Look, rect: CGRect)? {
        guard p.width > 0, p.height > 0, area.contains(spot) else { return nil }
        let sx = area.width / Double(p.width), sy = area.height / Double(p.height)
        var seen = [Bool](repeating: false, count: p.width * p.height)
        // The place can be a little beside the thing. Something set off only a little from what is around it needs a finer eye.
        for (dx, dy) in [(0.0, 0.0), (0, -4), (4, 0), (0, 4), (-4, 0), (0, -8), (6, -6), (8, 0), (6, 6), (0, 8), (-6, 6), (-8, 0), (-6, -6)] {
            let x = Int((spot.x + dx - area.minX) / sx), y = Int((spot.y + dy - area.minY) / sy)
            guard x >= 0, y >= 0, x < p.width, y < p.height else { continue }
            for give in [24, 12, 6] {
                if let found = grow(p, x, y, give, &seen, sx, sy) {
                    let rect = found.1.offsetBy(dx: area.minX, dy: area.minY)
                    if find(found.0, in: p, area: area).contains(where: { $0.intersects(rect) }) { return (found.0, rect) }
                }
            }
        }
        return nil
    }

    /// Everything of nearly the same colour that hangs together with one dot.
    private static func grow(_ p: Dots, _ x: Int, _ y: Int, _ give: Int, _ seen: inout [Bool], _ sx: Double, _ sy: Double) -> (Look, CGRect)? {
        let c = p.at(x, y), w = p.width, h = p.height
        func between(_ a: SIMD4<UInt8>) -> Bool { abs(Int(a.x) - Int(c.x)) <= give && abs(Int(a.y) - Int(c.y)) <= give && abs(Int(a.z) - Int(c.z)) <= give }
        var stack = [(x, y)], runs: [(y: Int, from: Int, to: Int)] = [], x0 = x, x1 = x + 1, y0 = y, y1 = y + 1, fits = true
        while fits, let (x, y) = stack.popLast() {
            if seen[y * w + x] { continue }
            var a = x, b = x + 1
            while a > 0, x1 - a <= w / 2, between(p.at(a - 1, y)) { a -= 1 }
            while b < w, b - x0 <= w / 2, between(p.at(b, y)) { b += 1 }
            for i in a..<b { seen[y * w + i] = true }
            runs.append((y, a, b)); x0 = min(x0, a); x1 = max(x1, b); y0 = min(y0, y); y1 = max(y1, y + 1)
            // Too big for a thing, or cut off by the edge of the picture.
            if x1 - x0 > w / 2 || y1 - y0 > h / 2 || a == 0 || b == w || y == 0 || y == h - 1 { fits = false; break }
            for next in [y - 1, y + 1] {
                var inside = false
                for i in a..<b { let ok = !seen[next * w + i] && between(p.at(i, next)); if ok, !inside { stack.append((i, next)) }; inside = ok }
            }
        }
        defer { for r in runs { for i in r.from..<r.to { seen[r.y * w + i] = false } } }
        let wide = x1 - x0, high = y1 - y0, count = runs.reduce(0) { $0 + $1.to - $1.from }
        guard fits, wide > 3, high > 3, Double(wide) * sx >= 5, Double(high) * sy >= 5, Double(count) >= 0.42 * Double(wide * high) else { return nil }
        // Nothing is written or drawn on it.
        var rows = [Int: (from: Int, to: Int)]()
        for r in runs { let o = rows[r.y] ?? (r.from, r.to); rows[r.y] = (min(o.from, r.from), max(o.to, r.to)) }
        guard solid(count, rows.values.reduce(0) { $0 + $1.to - $1.from } - count) else { return nil }
        // It has an edge. In a photo or a soft shade the colour just goes on changing.
        func apart(_ a: SIMD4<UInt8>, _ b: SIMD4<UInt8>) -> Int { max(abs(Int(a.x) - Int(b.x)), abs(Int(a.y) - Int(b.y)), abs(Int(a.z) - Int(b.z))) }
        var jumps = 0
        for (y, r) in rows { let n = min(1, (r.to - r.from) / 2); jumps += apart(p.at(r.from + n, y), p.at(max(0, r.from - 2), y)) + apart(p.at(r.to - 1 - n, y), p.at(min(w - 1, r.to + 1), y)) }
        guard Double(jumps) / Double(2 * rows.count) >= max(7, Double(give) * 0.9) else { return nil }
        // Its colour without the outermost dots, which are mixed with what is behind it.
        var many = [[Int]](repeating: [Int](repeating: 0, count: 256), count: 3)
        for r in runs { for i in r.from..<r.to { let a = p.at(i, r.y); many[0][Int(a.x)] += 1; many[1][Int(a.y)] += 1; many[2][Int(a.z)] += 1 } }
        func share(_ n: Int, _ part: Double) -> Int { var left = Double(count) * part; for v in 0..<256 { left -= Double(many[n][v]); if left < 0 { return v } }; return 255 }
        var low = SIMD4<UInt8>(0, 0, 0, 0), high4 = SIMD4<UInt8>(255, 255, 255, 255)
        for n in 0..<3 { low[n] = UInt8(max(0, share(n, 0.06) - give / 2)); high4[n] = UInt8(min(255, share(n, 0.94) + give / 2)) }
        return (Look(low: low, high: high4, size: CGSize(width: Double(wide) * sx, height: Double(high) * sy), fill: Double(count) / Double(wide * high)), CGRect(x: Double(x0) * sx, y: Double(y0) * sy, width: Double(wide) * sx, height: Double(high) * sy))
    }
}
