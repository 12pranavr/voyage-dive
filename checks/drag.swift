import CoreGraphics
import Foundation

/// The app's own drag with its hand on a line instead of on the Mac: every event is a line for the page. In: "quick X Y X2 Y2 STOP" (0: no stop) or "mac" when macOS would carry the thing.
@main struct Hand {
    struct Stop: Error {}
    final class Post: @unchecked Sendable { let lock = NSLock(); var lines: [String] = [], mac = false
        func put(_ l: String) { lock.withLock { if l == "mac" { mac = true } else { lines.append(l) } } }
        func take() -> String? { lock.withLock { lines.isEmpty ? nil : lines.removeFirst() } } }
    static func main() async {
        setvbuf(stdout, nil, _IOLBF, 0)
        let post = Post()
        Thread { while let l = readLine() { post.put(l) }; exit(0) }.start()
        while true {
            guard let l = post.take() else { try? await Task.sleep(nanoseconds: 1_000_000); continue }
            let w = l.split(separator: " "), v = w.dropFirst().compactMap { Double($0) }, a = CGPoint(x: v[0], y: v[1]), b = CGPoint(x: v[2], y: v[3]), start = ProcessInfo.processInfo.systemUptime
            var n = 0; post.lock.withLock { post.mac = false }
            try? await (w[0] == "quick" ? Carry.quick(from: a, to: b) : .slow(from: a, to: b)).play(ok: { n += 1; if n == Int(v[4]) { throw Stop() } }, carried: { post.lock.withLock { post.mac } }, sleep: { try await Task.sleep(nanoseconds: UInt64($0) * 1_000_000) }) { print($0, $1.x, $1.y) }
            print("end", (ProcessInfo.processInfo.systemUptime - start) * 1000)
        }
    }
}
