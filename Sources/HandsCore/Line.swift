import Foundation

/// The other end of a private line: JSON objects, one per line, both ways. A frame follows its own line as raw bytes.
public final class Peer: @unchecked Sendable {
    private let fd: Int32, lock = NSLock()
    private var rest: [UInt8] = [], dead = false
    init(_ fd: Int32) { self.fd = fd }

    /// Waits for the next line. Nil once the other side is gone.
    public func next() -> [String: Any]? {
        while true {
            if let i = rest.firstIndex(of: 10) {
                let line = Data(rest[..<i]); rest.removeSubrange(...i)
                if line.isEmpty { continue }
                return (try? JSONSerialization.jsonObject(with: line)) as? [String: Any] ?? [:]
            }
            var chunk = [UInt8](repeating: 0, count: 16384)
            let n = read(fd, &chunk, chunk.count)
            if n < 0, errno == EINTR { continue }
            guard n > 0, rest.count + n < 400_000 else { return nil }
            rest += chunk[0..<n]
        }
    }

    /// True once the other side hung up. Takes nothing off the line.
    public var gone: Bool {
        var p = pollfd(fd: fd, events: Int16(POLLIN), revents: 0), b: UInt8 = 0
        guard poll(&p, 1, 0) > 0 else { return false }
        return recv(fd, &b, 1, MSG_PEEK | MSG_DONTWAIT) == 0
    }

    @discardableResult public func send(_ d: [String: Any], bytes: UnsafeRawBufferPointer? = nil) -> Bool {
        guard var line = try? JSONSerialization.data(withJSONObject: d) else { return false }
        line.append(10)
        return lock.withLock { line.withUnsafeBytes(put) && (bytes.map(put) ?? true) }
    }
    private func put(_ b: UnsafeRawBufferPointer) -> Bool {
        var sent = 0
        while !dead, sent < b.count {
            let n = write(fd, b.baseAddress! + sent, b.count - sent)
            if n < 0, errno == EINTR { continue }
            if n <= 0 { dead = true } else { sent += n }
        }
        return !dead
    }
    /// Wakes up anything that waits on this line.
    public func hangUp() { shutdown(fd, SHUT_RDWR) }
    deinit { close(fd) }
}

/// A socket file only this Mac user can open. Nothing listens on the network.
public final class Line: @unchecked Sendable {
    public struct Broken: LocalizedError { let text: String; public var errorDescription: String? { text } }
    public static let folder = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Application Support/VoyageDive")
    private let path: String, serve: @Sendable (Peer) -> Void

    public init(_ name: String, _ serve: @escaping @Sendable (Peer) -> Void) { path = Line.folder.appendingPathComponent(name).path; self.serve = serve }

    public func start() throws {
        let folder = (path as NSString).deletingLastPathComponent
        try FileManager.default.createDirectory(atPath: folder, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700])
        chmod(folder, 0o700)
        var at = sockaddr_un(); at.sun_family = sa_family_t(AF_UNIX)
        guard path.utf8.count < MemoryLayout.size(ofValue: at.sun_path) else { throw Broken(text: "The path to the socket is too long.") }
        withUnsafeMutableBytes(of: &at.sun_path) { $0.copyBytes(from: path.utf8) }
        unlink(path)
        let listener = socket(AF_UNIX, SOCK_STREAM, 0), size = socklen_t(MemoryLayout<sockaddr_un>.size)
        let bound = withUnsafePointer(to: &at) { $0.withMemoryRebound(to: sockaddr.self, capacity: 1) { bind(listener, $0, size) } }
        guard listener >= 0, bound == 0, chmod(path, 0o600) == 0, listen(listener, 8) == 0 else { throw Broken(text: "Could not open the line to Claude (\(errno)).") }
        Thread.detachNewThread { [serve] in
            while true {
                let c = accept(listener, nil, nil)
                guard c >= 0 else { if errno == EINTR || errno == ECONNABORTED { continue }; return }
                var on: Int32 = 1, big: Int32 = 2_000_000, uid: uid_t = 0, gid: gid_t = 0
                setsockopt(c, SOL_SOCKET, SO_NOSIGPIPE, &on, socklen_t(MemoryLayout<Int32>.size))
                setsockopt(c, SOL_SOCKET, SO_SNDBUF, &big, socklen_t(MemoryLayout<Int32>.size))
                guard getpeereid(c, &uid, &gid) == 0, uid == getuid() else { close(c); continue }
                let peer = Peer(c)
                Thread.detachNewThread { serve(peer); peer.hangUp() }
            }
        }
    }
}
