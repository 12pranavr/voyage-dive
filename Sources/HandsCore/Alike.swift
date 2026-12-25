import Foundation

/// Whether a spot is still the one that was seen, in a program where nothing stands still: a film plays, the playhead passes, a button lights up under the pointer.
/// This only judges the picture. What is pressed there is judged by its names, as everywhere.
public enum Alike {
    /// One cell of a small picture is two points wide, so that letters still count. `reach` is how far it goes around the spot, `core` how much of that is the spot itself.
    public static let cell = 2.0, reach = 60.0, core = 22.0

    /// `was` and `now` are small pictures of the same place, four bytes a cell, `wide` cells in a row. `spot` is the cell that would be pressed.
    public static func same(_ was: [UInt8], _ now: [UInt8], wide: Int, spot: (x: Int, y: Int)) -> Bool {
        guard wide > 2, was.count == now.count, !was.isEmpty, was.count.isMultiple(of: wide * 4) else { return false }
        let a = Map(px: was, wide: wide), b = Map(px: now, wide: wide), r = Int(core / cell)
        guard (0..<wide).contains(spot.x), (0..<a.high).contains(spot.y) else { return false }
        let middle = a.cells { max(abs($0 - spot.x), abs($1 - spot.y)) <= r }
        return a.apart(b, middle) < 16 || a.lit(b, middle) || a.framed(b, spot, r)
    }

    private struct Map {
        let px: [UInt8], wide: Int
        var high: Int { px.count / 4 / wide }
        func cells(_ wanted: (Int, Int) -> Bool) -> [Int] { (0..<px.count / 4).filter { wanted($0 % wide, $0 / wide) } }
        private func light(_ i: Int) -> Double { 0.3 * Double(px[i * 4]) + 0.59 * Double(px[i * 4 + 1]) + 0.11 * Double(px[i * 4 + 2]) }
        /// How the light changes from a cell to the one on its right and to the one below it: the lines of the picture, whatever light falls on them.
        private func lines(_ i: Int) -> (Double, Double) { (i % wide + 1 < wide ? light(i + 1) - light(i) : 0, i / wide + 1 < high ? light(i + wide) - light(i) : 0) }
        /// How far the colours are apart: 0 is the same, 255 is black against white.
        func apart(_ o: Map, _ cells: [Int]) -> Double { cells.reduce(0.0) { sum, i in sum + (0..<3).reduce(0.0) { $0 + abs(Double(px[i * 4 + $1]) - Double(o.px[i * 4 + $1])) } } / Double(max(1, cells.count) * 3) }
        /// The same lines in another light, as when a button lights up. Two flat places have no lines, so they prove nothing.
        func lit(_ o: Map, _ cells: [Int]) -> Bool {
            var both = 0.0, mine = 0.0, other = 0.0, shift = 0.0
            for i in cells {
                let a = lines(i), b = o.lines(i)
                both += a.0 * b.0 + a.1 * b.1; mine += a.0 * a.0 + a.1 * a.1; other += b.0 * b.0 + b.1 * b.1
                shift += o.light(i) - light(i)
            }
            let n = Double(max(1, cells.count))
            return min(mine, other) / n > 60 && both > 0.8 * (mine * other).squareRoot() && abs(shift) / n < 70
        }
        /// Only the spot itself changed. All around it the picture is the same, and there is enough to see in it to know the place again.
        func framed(_ o: Map, _ spot: (x: Int, y: Int), _ r: Int) -> Bool {
            var tiles: [Int: (all: Int, changed: Int, lines: Double)] = [:]
            for i in 0..<px.count / 4 {
                let dx = i % wide - spot.x, dy = i / wide - spot.y
                // The edge of what changed belongs to neither.
                guard max(abs(dx), abs(dy)) > r + 2 else { continue }
                let side = { (d: Int) in d < -r / 2 ? 0 : d > r / 2 ? 2 : 1 }, l = lines(i)
                var t = tiles[side(dx) * 3 + side(dy)] ?? (0, 0, 0)
                t.all += 1; t.lines += l.0 * l.0 + l.1 * l.1
                if (0..<3).contains(where: { abs(Int(px[i * 4 + $0]) - Int(o.px[i * 4 + $0])) > 32 }) { t.changed += 1 }
                tiles[side(dx) * 3 + side(dy)] = t
            }
            let all = tiles.values.reduce(0) { $0 + $1.all }, changed = tiles.values.reduce(0) { $0 + $1.changed }
            // At the edge of the screen a side is missing. A window that came up covers at least one side.
            return tiles.count >= 5 && Double(changed) < 0.08 * Double(all) && tiles.values.allSatisfy { Double($0.changed) < 0.3 * Double($0.all) } && tiles.values.filter { $0.lines / Double($0.all) > 60 }.count >= 3
        }
    }
}
