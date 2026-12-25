import AppKit
import HandsCore
import ScreenCaptureKit

/// Live pictures of a part of the screen, for one who looks each through the moment it comes. Nothing is kept, and nothing of it leaves the app.
final class Live: NSObject, SCStreamOutput, SCStreamDelegate, @unchecked Sendable {
    private let see: (Dots, Double) -> Void, lost: (String) -> Void
    private var stream: SCStream?

    /// Only the windows of these programs are in the pictures, also when others lie over them. `scale`: dots for a point.
    init(_ d: SCDisplay, _ apps: [SCRunningApplication], area: CGRect, scale: Double, fps: Int, see: @escaping (Dots, Double) -> Void, lost: @escaping (String) -> Void) async throws {
        self.see = see; self.lost = lost
        super.init()
        let c = SCStreamConfiguration()
        c.sourceRect = area.offsetBy(dx: -d.frame.minX, dy: -d.frame.minY)
        c.width = max(2, Int(area.width * scale)); c.height = max(2, Int(area.height * scale))
        c.minimumFrameInterval = CMTime(value: 1, timescale: CMTimeScale(fps)); c.queueDepth = 3
        c.pixelFormat = kCVPixelFormatType_32BGRA; c.showsCursor = false; c.colorSpaceName = CGColorSpace.sRGB
        let s = SCStream(filter: SCContentFilter(display: d, including: apps, exceptingWindows: []), configuration: c, delegate: self)
        try s.addStreamOutput(self, type: .screen, sampleHandlerQueue: DispatchQueue(label: "voyage.live", qos: .userInteractive))
        try await s.startCapture()
        stream = s
    }
    func stream(_: SCStream, didOutputSampleBuffer b: CMSampleBuffer, of type: SCStreamOutputType) {
        guard type == .screen, let info = (CMSampleBufferGetSampleAttachmentsArray(b, createIfNecessary: false) as? [[SCStreamFrameInfo: Any]])?.first,
              [SCFrameStatus.complete, .started].contains(where: { $0.rawValue == info[.status] as? Int }), let px = b.imageBuffer else { return }
        CVPixelBufferLockBaseAddress(px, .readOnly); defer { CVPixelBufferUnlockBaseAddress(px, .readOnly) }
        guard let base = CVPixelBufferGetBaseAddress(px) else { return }
        // The stamp is the moment the picture was made, in seconds since the Mac started, the same clock as everywhere here.
        see(Dots(base, width: CVPixelBufferGetWidth(px), height: CVPixelBufferGetHeight(px), row: CVPixelBufferGetBytesPerRow(px)), b.presentationTimeStamp.seconds)
    }
    func stream(_: SCStream, didStopWithError e: Error) { lost(e.localizedDescription) }
    func stop() { guard let s = stream else { return }; stream = nil; Task { try? await s.stopCapture() } }
}

/// One run of the reflex on the real screen. `Reflex` decides, this gives it the pictures, the look before a press and the hand.
/// What the owner does ends it through `Hands`, like any other step.
final class Reaction: Ground, @unchecked Sendable {
    /// What only `Hands` can tell. `free`: nothing speaks against a press right now. `barred`: why nothing is pressed by itself on these pages. `drafting`: words are waiting to be sent.
    struct Rules { let free: @MainActor () -> Bool, barred: @MainActor ([Screen.Page]) -> String?, drafting: () async -> Bool, place: Safety.Readers }
    private let peer: Peer, f: Front, what: String, rules: Rules, first: Screen.Under, window: Win, lock = NSLock(), pictures = Newest<(found: [CGRect], at: Double)>()
    // Eyes of their own, so that a long look for somebody else never holds up the one before a press.
    private let screen = Screen(), watcher = Screen()
    private var live: Live?, why: String?, words: Bool, fine: Set<[String]> = [], look: Task<String?, Never>?, sent = 0.0
    let area: CGRect

    /// `first` is the place that was judged before the start, `window` the one in front then. `words`: some were waiting.
    init(_ peer: Peer, _ f: Front, _ what: String, look: Spots.Look, area: CGRect, first: Screen.Under, window: Win, words: Bool, rules: Rules) async throws {
        (self.peer, self.f, self.what, self.rules, self.first, self.window, self.words) = (peer, f, what, rules, first, window, words)
        let all = try await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: true)
        guard let app = all.applications.first(where: { $0.processID == f.pid }), !Policy.unseen(app.bundleIdentifier),
              let d = all.displays.first(where: { $0.frame.contains(CGPoint(x: area.midX, y: area.midY)) }) ?? all.displays.first(where: { $0.frame.intersects(area) }) else { throw Miss("I cannot see that window") }
        let area = area.intersection(d.frame).integral
        guard area.width > 8, area.height > 8 else { throw Miss("that part is not on the screen") }
        self.area = area
        // About ten dots across are enough to know a thing by its size, and a small picture is looked through sooner.
        let scale = max(0.5, min(2, 10 / min(look.size.width, look.size.height)))
        live = try await Live(d, [app], area: area, scale: scale, fps: 120,
                              see: { [pictures] dots, at in pictures.put((Spots.find(look, in: dots, area: area), at)) },
                              lost: { [weak self] in self?.end("the picture stopped: \($0)") })
    }

    /// Runs until something ends it. The answer is the last line for Jarvis.
    func run(seconds: Double, most: Int, asked: CGPoint) async -> [String: Any] {
        let start = now
        var r = Reflex(start: start, seconds: seconds, most: most, asked: asked)
        peer.send(["ok": true, "area": await Hands.list(area)])
        let watch = [Task { await self.watchLine() }, Task { await self.watchPage() }, Task { await self.watchWords() }]
        let end = await r.run(self)
        for w in watch { w.cancel() }
        close(); look?.cancel()
        return ["end": end, "n": r.presses, "ms": r.ms, "seconds": ((now - start) * 10).rounded() / 10]
    }

    func close() { live?.stop() }

    // MARK: what the engine asks for

    var now: Double { ProcessInfo.processInfo.systemUptime }
    var pointer: CGPoint { Input.pointer }
    var over: String? { lock.withLock { why } }
    private func end(_ reason: String) { lock.withLock { why = why ?? reason } }

    func picture(_ wait: Double) async -> (found: [CGRect], at: Double)? { await pictures.take(wait) }
    func move(_ p: CGPoint) { try? Input.move(p) }
    func check(_ p: CGPoint) { look = Task { await self.judge(p) } }
    func verdict() async -> String? { await look?.value }

    /// The look before every press: it still is the app, the window and the page that were judged, and what macOS says is there passes the check of all other presses.
    private func judge(_ p: CGPoint) async -> String? {
        var under: Screen.Under?
        for _ in 0..<3 where under == nil { under = await screen.below(p) }
        guard let u = under else { return "I cannot tell what is at that place" }
        guard u.owner == f.pid else { return "that place belongs to another app, not \(f.name)" }
        guard area.contains(p), u.box == first.box else { return "another window is there now" }
        guard u.pages.last?.address == first.pages.last?.address else { return "another page is there now" }
        if let why = await barred(u.pages) { return why }
        let names = Safety.names(what, own: u.role.isEmpty ? nil : Target(role: u.role, label: u.label), browser: Policy.isBrowser(f.bundle), around: u.names)
        return await Reflex.refuses(names, bundle: f.bundle, drafting: lock.withLock { words }, place: rules.place, said: { [screen] in await screen.around(at: p, $0) }).map { "I did not press there: \($0)" }
    }
    /// Each page is judged once, as long as its address and its title stay the same.
    private func barred(_ pages: [Screen.Page]) async -> String? {
        let key = pages.flatMap { [$0.address ?? "", $0.title] }
        if lock.withLock({ fine.contains(key) }) { return nil }
        if let why = await rules.barred(pages) { return why }
        lock.withLock { _ = fine.insert(key) }
        return nil
    }

    /// The last word is on the main thread, where also every key and click of the owner arrives, so nothing can come in between.
    func press(_ p: CGPoint) async -> Bool {
        let went = await MainActor.run { () -> Bool in
            guard !Task.isCancelled, over == nil, rules.free() else { return false }
            Input.button(.leftMouseDown, p)
            return true
        }
        guard went else { return false }
        // Some pages and games only see a button that is down for a moment. It always comes up again.
        try? await Task.sleep(nanoseconds: 16_000_000)
        Input.button(.leftMouseUp, p)
        return true
    }
    func told(_ r: Reflex) {
        guard now - sent >= 0.25 else { return }
        sent = now
        peer.send(["n": r.presses, "ms": r.ms])
    }

    // MARK: the watch

    /// Jarvis's side ends it with any word on the line, or by hanging up. Another app in front ends it too.
    private func watchLine() async {
        while !Task.isCancelled {
            if peer.waits(0) { return end(peer.next() == nil ? "nobody was listening any more" : "Jarvis ended it") }
            if await !MainActor.run(body: { Front.current()?.pid == f.pid }) { return end("another app came to the front") }
            try? await sleepMS(60)
        }
    }
    /// The window in front and the address of its page, five times a second or more. A box that opens over the page is another window.
    private func watchPage() async {
        var was: String?, lost = 0, web = true
        while !Task.isCancelled {
            if let w = await watcher.focused(f.pid), w != window { return end("another window came to the front") }
            if web {
                let p = await watcher.page(f)
                if let a = p?.address { was = was ?? a; lost = 0; if a != was { return end("the page changed") } }
                else if was == nil, !Policy.isBrowser(f.bundle) { web = false }     // an app without pages
                else { lost += 1; if lost == 3 { return end("I cannot tell any more which page this is") } }
                if let p, let why = await barred([p]) { return end(why) }
            }
            try? await sleepMS(120)
        }
    }
    /// Whether words are waiting to be sent. That takes a look through the whole window, up to 0.7 s of it, and only a page itself can change it, because a key of the owner ends the reflex. So it gets a tenth of the time.
    private func watchWords() async {
        var pause = 1200
        while !Task.isCancelled {
            try? await sleepMS(pause)
            guard !Task.isCancelled else { return }
            let start = now, w = await rules.drafting()
            lock.withLock { words = w }; pause = max(1200, min(4000, Int((now - start) * 10_000)))
        }
    }
}
