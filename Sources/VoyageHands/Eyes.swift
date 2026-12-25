import AppKit
import HandsCore
import ScreenCaptureKit
import Vision

/// Jarvis's eyes: pictures of the screen, only when asked, and the words in them, read on this Mac. Windows of password apps are never in a picture.
@MainActor final class Eyes {
    /// `area` is in screen points from the top left, `at` in seconds since the Mac started, so an old picture can be told from a new one.
    struct Picture: @unchecked Sendable { let id: Int, image: CGImage, area: CGRect, at: Double, front: pid_t? }
    struct Word: Sendable { let text: String, rect: CGRect }

    static var open: Bool { CGPreflightScreenCaptureAccess() }
    private(set) var last: Picture?
    private var count = 0, tidy: Task<Void, Never>?
    private let file = Line.folder.appendingPathComponent("advance.jpg")

    /// `only`: nothing but the windows of this program is in the picture, also when others lie over them.
    func look(_ area: CGRect?, scale: Double, marks: Bool = false, keep: Bool = true, only: pid_t? = nil) async throws -> Picture {
        let all = try await SCShareableContent.excludingDesktopWindows(false, onScreenWindowsOnly: true), pointer = Input.pointer
        let wanted = area.map { CGPoint(x: $0.midX, y: $0.midY) } ?? pointer
        guard let d = all.displays.first(where: { $0.frame.contains(wanted) }) ?? all.displays.first else { throw Miss("there is no screen") }
        // Jarvis's own drawings are left out, so the picture shows what is really there.
        let hidden = all.windows.filter { w in
            let id = w.owningApplication?.bundleIdentifier ?? ""
            return Policy.unseen(id) || (id.hasPrefix("in.voyage.") && !marks && (w.windowLayer != 0 || ["in.voyage.hands", "in.voyage.advance"].contains(id)))
        }
        let part = (area ?? d.frame).intersection(d.frame).integral
        guard part.width > 1, part.height > 1 else { throw Miss("that place is not on the screen") }
        let c = SCStreamConfiguration()
        c.sourceRect = part.offsetBy(dx: -d.frame.minX, dy: -d.frame.minY)
        c.width = Int(part.width * scale); c.height = Int(part.height * scale)
        c.showsCursor = false; c.colorSpaceName = CGColorSpace.sRGB
        let at = ProcessInfo.processInfo.systemUptime, front = Front.current()?.pid
        let one = only.map { pid in all.windows.filter { $0.owningApplication?.processID == pid && !Policy.unseen($0.owningApplication?.bundleIdentifier ?? "") } }
        if let one, one.isEmpty { throw Miss("that app has no window on the screen") }
        let image = try await SCScreenshotManager.captureImage(contentFilter: one.map { SCContentFilter(display: d, including: $0) } ?? SCContentFilter(display: d, excludingWindows: hidden), configuration: c)
        count += 1
        let p = Picture(id: count, image: image, area: part, at: at, front: front)
        if keep { last = p }
        return p
    }

    func save(_ p: Picture, scale: Double) async throws -> URL {
        let file = file
        try await Task.detached { try Self.write(p.image, CGSize(width: p.area.width * scale, height: p.area.height * scale), to: file) }.value
        tidy?.cancel()
        tidy = Task { try? await Task.sleep(for: .seconds(240)); if !Task.isCancelled { try? FileManager.default.removeItem(at: file) } }
        return file
    }
    func forget() { last = nil; try? FileManager.default.removeItem(at: file) }

    nonisolated static func write(_ image: CGImage, _ size: CGSize, to file: URL) throws {
        var image = image
        if image.width != Int(size.width), let c = CGContext(data: nil, width: Int(size.width), height: Int(size.height), bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) {
            c.interpolationQuality = .high; c.draw(image, in: CGRect(origin: .zero, size: size)); image = c.makeImage() ?? image
        }
        let data = NSMutableData()
        guard let out = CGImageDestinationCreateWithData(data, "public.jpeg" as CFString, 1, nil) else { throw Miss("could not save the picture") }
        CGImageDestinationAddImage(out, image, [kCGImageDestinationLossyCompressionQuality: 0.86] as CFDictionary)
        guard CGImageDestinationFinalize(out) else { throw Miss("could not save the picture") }
        // A new file for the owner only, then put in place in one go, so nobody reads half a picture.
        let part = file.path + ".part"
        guard FileManager.default.createFile(atPath: part, contents: data as Data, attributes: [.posixPermissions: 0o600]), rename(part, file.path) == 0 else { throw Miss("could not save the picture") }
    }

    /// The words in a picture, with their places on the screen.
    nonisolated static func words(_ p: Picture) async -> [Word] {
        await Task.detached {
            let r = VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.usesLanguageCorrection = false
            try? VNImageRequestHandler(cgImage: p.image).perform([r])
            return (r.results ?? []).compactMap { o in
                guard let t = o.topCandidates(1).first, t.confidence > 0.25 else { return nil }
                let b = o.boundingBox, a = p.area
                return Word(text: t.string, rect: CGRect(x: a.minX + b.minX * a.width, y: a.minY + (1 - b.maxY) * a.height, width: b.width * a.width, height: b.height * a.height))
            }
        }.value
    }

    /// What is written at a spot, read fresh from the screen.
    func text(at p: CGPoint) async -> String? {
        guard let near = try? await look(CGRect(x: p.x - 130, y: p.y - 30, width: 260, height: 60), scale: 2, keep: false) else { return nil }
        return await Self.words(near).first { $0.rect.insetBy(dx: -10, dy: -8).contains(p) }?.text
    }

    /// Whether a spot still looks as it did in that picture. Never compared with a newer one: somebody may have looked again while a question was open.
    func same(_ p: CGPoint, as old: Picture) async throws -> Bool {
        let box = CGRect(x: p.x - 22, y: p.y - 22, width: 44, height: 44).intersection(old.area).integral
        let s = Double(old.image.width) / old.area.width
        guard let was = old.image.cropping(to: CGRect(x: (box.minX - old.area.minX) * s, y: (box.minY - old.area.minY) * s, width: box.width * s, height: box.height * s)) else { return false }
        return Self.apart(was, try await look(box, scale: 1, keep: false).image) < 16
    }
    /// The same question for a program in which the picture never stands still, see `Alike`. It looks three times, because one look can meet the moment of a change.
    func close(_ p: CGPoint, as old: Picture) async throws -> Bool {
        let r = Alike.reach, box = CGRect(x: p.x - r, y: p.y - r, width: 2 * r, height: 2 * r).intersection(old.area).integral
        let s = Double(old.image.width) / old.area.width, wide = Int(box.width / Alike.cell), high = Int(box.height / Alike.cell)
        guard wide > 2, high > 2, let was = old.image.cropping(to: CGRect(x: (box.minX - old.area.minX) * s, y: (box.minY - old.area.minY) * s, width: box.width * s, height: box.height * s)) else { return false }
        let then = Self.small(was, wide, high), spot = (x: Int((p.x - box.minX) / Alike.cell), y: Int((p.y - box.minY) / Alike.cell))
        for i in 0..<3 {
            if i > 0 { try await sleepMS(110) }
            // As sharp as the old picture was, or the letters would differ by that alone.
            if Alike.same(then, Self.small(try await look(box, scale: s, keep: false).image, wide, high), wide: wide, spot: spot) { return true }
        }
        return false
    }
    /// A picture in few cells, four bytes each, from the top left.
    nonisolated static func small(_ i: CGImage, _ wide: Int, _ high: Int) -> [UInt8] {
        var px = [UInt8](repeating: 0, count: wide * high * 4)
        CGContext(data: &px, width: wide, height: high, bitsPerComponent: 8, bytesPerRow: wide * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)?.draw(i, in: CGRect(x: 0, y: 0, width: wide, height: high))
        return px
    }
    /// How far two pictures are apart: 0 is the same, 255 is black against white.
    nonisolated static func apart(_ a: CGImage, _ b: CGImage) -> Double {
        let x = small(a, 16, 16), y = small(b, 16, 16)
        return zip(x, y).reduce(0.0) { $0 + abs(Double($1.0) - Double($1.1)) } / Double(x.count) * 4 / 3
    }
}

/// A game in the window in front. Frames go out as fast as they are drawn, keys and clicks come in.
/// Everything that is held down is let go the moment the game ends, the owner leaves it, or Jarvis's side goes away.
final class Play: NSObject, SCStreamOutput, SCStreamDelegate, @unchecked Sendable {
    private let peer: Peer, area: CGRect, lock = NSLock()
    private var stream: SCStream?, held = Set<UInt16>(), pressed: CGPoint?, frames = 0, gone = false, off: [CGRect] = []
    /// Places in the window that a click of the game never hits, such as "Buy now".
    var hot: [CGRect] { get { lock.withLock { off } } set { lock.withLock { off = newValue } } }
    private(set) var live = true, why = ""
    var away: Bool { get { lock.withLock { gone } } set { let left = lock.withLock { defer { gone = newValue }; return newValue && !gone }; if left { letGo() } } }

    @MainActor init(_ peer: Peer, pid: pid_t, area: CGRect, width: Int, fps: Int) async throws {
        self.peer = peer; self.area = area
        super.init()
        let all = try await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: true)
        guard let w = all.windows.filter({ $0.owningApplication?.processID == pid && $0.windowLayer == 0 }).min(by: { Self.off($0.frame, area) < Self.off($1.frame, area) }) else { throw Miss("I cannot see that window") }
        let c = SCStreamConfiguration()
        c.width = width; c.height = Int(Double(width) * area.height / area.width)
        c.minimumFrameInterval = CMTime(value: 1, timescale: CMTimeScale(fps)); c.queueDepth = 3
        c.pixelFormat = kCVPixelFormatType_32BGRA; c.showsCursor = false; c.colorSpaceName = CGColorSpace.sRGB
        let s = SCStream(filter: SCContentFilter(desktopIndependentWindow: w), configuration: c, delegate: self)
        try s.addStreamOutput(self, type: .screen, sampleHandlerQueue: DispatchQueue(label: "voyage.frames", qos: .userInteractive))
        peer.send(["ok": true, "area": Hands.list(area), "size": [c.width, c.height]])
        try await s.startCapture()
        stream = s
    }
    private static func off(_ a: CGRect, _ b: CGRect) -> Double { abs(a.minX - b.minX) + abs(a.minY - b.minY) + abs(a.width - b.width) + abs(a.height - b.height) }

    func stream(_: SCStream, didOutputSampleBuffer b: CMSampleBuffer, of type: SCStreamOutputType) {
        guard live, type == .screen, let info = (CMSampleBufferGetSampleAttachmentsArray(b, createIfNecessary: false) as? [[SCStreamFrameInfo: Any]])?.first,
              info[.status] as? Int == SCFrameStatus.complete.rawValue, let px = b.imageBuffer else { return }
        CVPixelBufferLockBaseAddress(px, .readOnly); defer { CVPixelBufferUnlockBaseAddress(px, .readOnly) }
        guard let base = CVPixelBufferGetBaseAddress(px) else { return }
        let w = CVPixelBufferGetWidth(px), h = CVPixelBufferGetHeight(px), row = CVPixelBufferGetBytesPerRow(px)
        frames += 1
        // The stamp is the moment the frame was made, on the same clock Jarvis's side reads.
        let head: [String: Any] = ["f": frames, "t": b.presentationTimeStamp.seconds, "w": w, "h": h, "n": w * h * 4, "away": away]
        if row == w * 4 { peer.send(head, bytes: UnsafeRawBufferPointer(start: base, count: w * h * 4)) } else {
            var tight = [UInt8](repeating: 0, count: w * h * 4)
            tight.withUnsafeMutableBytes { t in for y in 0..<h { memcpy(t.baseAddress! + y * w * 4, base + y * row, w * 4) } }
            tight.withUnsafeBytes { _ = peer.send(head, bytes: $0) }
        }
    }
    func stream(_: SCStream, didStopWithError e: Error) { finish("the picture stopped: \(e.localizedDescription)") }

    /// Takes what Jarvis's side sends until the game is over. Runs on the line's own thread.
    func listen() {
        while live, let a = peer.next() {
            if a["stop"] != nil { break }
            // An action that comes from an old frame is dropped. Letting go is never dropped.
            let old = (a["t"] as? Double).map { CMClockGetTime(CMClockGetHostTimeClock()).seconds - $0 > 0.3 } ?? false
            if let k = a["k"] as? String, let code = Game.keys[k] {
                let down = a["d"] as? Int == 1
                lock.withLock { if down ? live && !gone && !old && held.insert(code).inserted : held.remove(code) != nil { Input.hold(code, down) } }
            } else if let m = a["m"] as? [Double], m.count == 2 {
                let p = CGPoint(x: area.minX + max(0.002, min(0.998, m[0])) * area.width, y: area.minY + max(0.002, min(0.998, m[1])) * area.height)
                lock.withLock {
                    switch a["b"] as? String {
                    case "down": if live, !gone, !old, pressed == nil, !off.contains(where: { $0.contains(p) }) { pressed = p; Input.button(.leftMouseDown, p) }
                    case "up": if pressed != nil { pressed = nil; Input.button(.leftMouseUp, p) }
                    default: if live, !gone { if pressed != nil { pressed = p }; Input.button(pressed == nil ? .mouseMoved : .leftMouseDragged, p) }
                    }
                }
            }
        }
        finish("Jarvis is done playing")
    }

    private func letGo() {
        lock.withLock {
            for k in held { Input.hold(k, false) }
            held = []
            if let p = pressed { Input.button(.leftMouseUp, p); pressed = nil }
        }
    }
    func finish(_ reason: String) {
        guard lock.withLock({ defer { live = false }; if live { why = reason }; return live }) else { return }
        letGo()
        if let stream { Task { try? await stream.stopCapture() } }
        peer.send(["end": reason]); peer.hangUp()
    }
}
