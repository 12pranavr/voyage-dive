import AppKit
import AVFoundation
import Carbon.HIToolbox
import HandsCore
import WebKit

/// The files of the pages. The dive script copies them here from the project, since an app that reads ~/Downloads makes macOS ask.
let pages = Line.folder.appendingPathComponent("stage")

/// A see-through panel over everything. It never takes a click unless the page says there is something to click under the mouse.
final class Pane: NSPanel {
    var clicked: (CGPoint) -> Void = { _ in }, disturbed: () -> Void = {}, typing = false
    weak var page: NSView?     // the web view: it is not the whole content any more, because the blur lies below it
    init(_ level: Int) {
        super.init(contentRect: .zero, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        isOpaque = false; backgroundColor = .clear; self.level = NSWindow.Level(level); hasShadow = false; isReleasedWhenClosed = false; hidesOnDeactivate = false; ignoresMouseEvents = true
        collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary, .ignoresCycle]
    }
    override func constrainFrameRect(_ r: NSRect, to _: NSScreen?) -> NSRect { r }
    override var canBecomeKey: Bool { typing }
    override func sendEvent(_ e: NSEvent) {
        if e.type == .leftMouseDown { clicked(CGPoint(x: e.locationInWindow.x, y: frame.height - e.locationInWindow.y)) }
        if ours(e) { back(); return disturbed() }
        if typing || ![.leftMouseDown, .leftMouseUp, .leftMouseDragged].contains(e.type) { super.sendEvent(e) }
    }
    /// This app has no menu, so the usual keys for cut, copy, paste, undo and select all are looked up here, and go to the page.
    override func performKeyEquivalent(with e: NSEvent) -> Bool {
        if ours(e) { back(); disturbed(); return true }
        let edits = ["x": "cut:", "c": "copy:", "v": "paste:", "a": "selectAll:", "z": "undo:"]
        if typing, e.type == .keyDown, e.modifierFlags.intersection([.command, .shift, .option, .control]) == .command, let k = e.charactersIgnoringModifiers?.lowercased(), let edit = edits[k] { return NSApp.sendAction(Selector(edit), to: page, from: self) }
        return super.performKeyEquivalent(with: e)
    }
    /// The last guard: what Voyage Advance types is meant for the app below, so it never gets into a field of this page.
    private func ours(_ e: NSEvent) -> Bool {
        guard [.keyDown, .keyUp].contains(e.type), let pid = e.cgEvent?.getIntegerValueField(.eventSourceUnixProcessID), pid > 0 else { return false }
        return NSRunningApplication(processIdentifier: pid_t(pid))?.bundleIdentifier?.hasPrefix("in.voyage.") == true
    }
    /// Gives the keyboard back to the app in front. macOS does that when the panel is ordered out, and not when it only resigns.
    func back() {
        typing = false
        if isKeyWindow { orderOut(nil); orderFrontRegardless() }
    }
}

/// What the panel holds: the page over all of it, and the blur of its glass panes below the page. It counts from the top, like the page does.
final class Floor: NSView { override var isFlipped: Bool { true } }

/// A mask that is there on the screen and missing in every picture and film of it. It is one black frame that macOS was asked to protect from capture. On the screen it covers the page as a whole, so all of the page is seen. In a capture the frame is left out, and with it what lies under it.
@MainActor final class Veil {
    let layer = AVSampleBufferDisplayLayer(), since = ProcessInfo.processInfo.systemUptime
    init() { layer.videoGravity = .resize; layer.preventsCapture = true; look() }
    /// Without its frame the mask is empty, and then the owner would see nothing either. So the frame is given again whenever it is gone, for example after the Mac slept.
    @discardableResult func look() -> Bool {
        let r = layer.sampleBufferRenderer
        if r.status == .failed || r.requiresFlushToResumeDecoding { r.flush() }
        if !layer.isReadyForDisplay, let f = Self.frame { r.enqueue(f) }
        return layer.isReadyForDisplay
    }
    static let frame: CMSampleBuffer? = {
        var p: CVPixelBuffer?, form: CMVideoFormatDescription?, out: CMSampleBuffer?, time = CMSampleTimingInfo(duration: .invalid, presentationTimeStamp: .zero, decodeTimeStamp: .invalid)
        guard CVPixelBufferCreate(nil, 16, 16, kCVPixelFormatType_32BGRA, [kCVPixelBufferIOSurfacePropertiesKey: [:] as CFDictionary] as CFDictionary, &p) == kCVReturnSuccess, let p else { return nil }
        CVPixelBufferLockBaseAddress(p, [])
        if let base = CVPixelBufferGetBaseAddress(p) { var black: UInt32 = 0xFF00_0000; memset_pattern4(base, &black, CVPixelBufferGetBytesPerRow(p) * 16) }     // blue, green, red, and full cover
        CVPixelBufferUnlockBaseAddress(p, [])
        CMVideoFormatDescriptionCreateForImageBuffer(allocator: nil, imageBuffer: p, formatDescriptionOut: &form)
        guard let form else { return nil }
        CMSampleBufferCreateReadyWithImageBuffer(allocator: nil, imageBuffer: p, formatDescription: form, sampleTiming: &time, sampleBufferOut: &out)
        if let out, let notes = CMSampleBufferGetSampleAttachmentsArray(out, createIfNecessary: true) as? [NSMutableDictionary] { notes.first?[kCMSampleAttachmentKey_DisplayImmediately] = true }
        return out
    }()
}

/// What the page lies in. The veil is over it only while others may see this screen.
final class Sheet: NSView {
    private(set) var veil: Veil?
    override var isFlipped: Bool { true }
    override func layout() { super.layout(); fit() }
    func cover(_ on: Bool) { veil = on ? Veil() : nil; layer?.mask = veil?.layer; fit() }
    private func fit() { CATransaction.begin(); CATransaction.setDisableActions(true); veil?.layer.frame = bounds; CATransaction.commit() }
}

/// The page that shows Jarvis's cursor, words and drawings. One lies over everything, one behind the windows on the wallpaper.
@MainActor final class Overlay: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
    private(set) var alone = false, away = false
    let panel: Pane
    let web: WKWebView, tell: ([String: Any]) -> Void
    private let floor = Floor(), sheet = Sheet()
    private var hot: [CGRect] = [], busy = false, loaded = false, waiting: [CheckedContinuation<Void, Never>] = [], pump: Task<Void, Never>?
    // Not NSGlassEffectView: its header promises nothing for a panel that is never key, and offers no way to keep it active. This one blends with what lies behind the window and stays active, and fullScreenUI is its thinnest material, half see-through in the light look and in the dark one. The others are nearly grey plates.
    private var blurs: [NSVisualEffectView] = [], bends: [Double] = [], whites: [Bool?] = []

    init(level: Int, tell: @escaping ([String: Any]) -> Void) {
        self.tell = tell
        let c = WKWebViewConfiguration(); c.websiteDataStore = .nonPersistent(); c.preferences.inactiveSchedulingPolicy = .none
        web = WKWebView(frame: .zero, configuration: c); panel = Pane(level)
        super.init()
        web.setValue(false, forKey: "drawsBackground"); web.navigationDelegate = self
        c.userContentController.add(self, name: "stage")
        c.userContentController.addUserScript(WKUserScript(source: "document.documentElement.classList.add('glass','white')", injectionTime: .atDocumentStart, forMainFrameOnly: true))     // here is somebody who blurs, in white and in dark, so the page may tint its glass less
        floor.wantsLayer = true; sheet.wantsLayer = true; for v in [sheet, web] { v.autoresizingMask = [.width, .height] }
        sheet.addSubview(web); floor.addSubview(sheet); panel.contentView = floor; panel.page = web
        panel.clicked = { [weak self] at in self?.call("stage.click(\(at.x),\(at.y))") }
        panel.disturbed = { [weak self] in self?.call("stage.take([{a:'type'}])") }
        load()
    }

    /// `on`: what is shown here stays out of every picture and film of the screen. Whoever sees it shared does not see Jarvis, and its owner still does. `away`: not even that is sure, so nothing is shown at all.
    /// The page lies under a mask for that, which macOS protects like a film (Veil). The blur has no such mask, so for this time the page is solid and not glass.
    /// The window itself must not be left out (sharingType = .none). On macOS 26 a see-through window is then not drawn for its owner either while something takes the picture of the screen. That is how it was on 25 Dec 2026 in a real Meet, and other projects say the same.
    func keep(_ on: Bool, away gone: Bool) {
        if gone != away { away = gone; panel.alphaValue = gone ? 0 : 1; if gone { panel.ignoresMouseEvents = true } }
        if on, alone, let v = sheet.veil, !v.look(), ProcessInfo.processInfo.systemUptime - v.since > 2 { sheet.cover(true) }     // a mask without its frame hides the page from everybody, its owner as well. So it gets a new one
        guard on != alone else { return }
        alone = on; sheet.cover(on); if on { pour([]) }
        if loaded { call("stage.solid(\(on))") }
    }
    /// When the display was asleep, nobody knows what became of the frame of the mask. So it gets a new one.
    func woke() { if alone, sheet.veil != nil { sheet.cover(true) } }
    /// For the log: 0 there is no mask and anybody can see it, 1 the mask is still empty, 2 it is there with its frame.
    var mask: Int { !alone ? 0 : sheet.veil?.look() == true ? 2 : 1 }
    func load() { panel.back(); loaded = false; hot = []; busy = false; pour([]); web.loadFileURL(pages.appendingPathComponent("overlay.html"), allowingReadAccessTo: pages) }
    func webView(_: WKWebView, didFinish _: WKNavigation!) { if alone { call("stage.solid(true)") }; loaded = true; for w in waiting { w.resume() }; waiting = [] }
    func webViewWebContentProcessDidTerminate(_: WKWebView) { load() }     // a page that has died must not keep the keyboard
    private func call(_ js: String) { web.evaluateJavaScript(js, completionHandler: nil) }

    /// Runs drawing commands in the page and gives back what it answers.
    func run(_ cmds: [Any]) async throws -> Any? {
        guard let screen = NSScreen.screens.first else { return nil }
        if !panel.isVisible { panel.setFrame(screen.frame, display: true); panel.orderFrontRegardless() }
        if !loaded { await withCheckedContinuation { waiting.append($0) } }
        if alone { sheet.veil?.look() }
        return try await web.callAsyncJavaScript("return await stage.take(cmds)", arguments: ["cmds": cmds.map(pointed)], in: nil, contentWorld: .page)
    }
    /// `ghost` draws the owner's pointer while the real one is away. It gets the picture that the pointer has right now, so that a text cursor stays a text cursor, and without x and y also its place. Without a picture the page draws an arrow.
    private func pointed(_ cmd: Any) -> Any {
        guard var d = cmd as? [String: Any], d["a"] as? String == "ghost", d["x"] != nil || d["ms"] != nil else { return cmd }
        if d["x"] == nil { let m = NSEvent.mouseLocation; d["x"] = m.x - panel.frame.minX; d["y"] = panel.frame.maxY - m.y }
        guard let c = NSCursor.currentSystem, case let s = c.image.size, (1...128).contains(s.width), (1...128).contains(s.height),
              let bits = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(s.width * 2), pixelsHigh: Int(s.height * 2), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0) else { return d }
        bits.size = s; NSGraphicsContext.saveGraphicsState(); defer { NSGraphicsContext.restoreGraphicsState() }
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bits); c.image.draw(in: CGRect(origin: .zero, size: s))
        guard let png = bits.representation(using: .png, properties: [:]) else { return d }
        d["img"] = "data:image/png;base64," + png.base64EncodedString(); d["at"] = [c.hotSpot.x, c.hotSpot.y]; d["size"] = [s.width, s.height]
        return d
    }

    func userContentController(_: WKUserContentController, didReceive m: WKScriptMessage) {
        guard m.frameInfo.isMainFrame, let d = m.body as? [String: Any] else { return }
        if d["ev"] != nil {
            guard d["ev"] as? String == "typed" || d["what"] as? String == "typed" else { return tell(d) }
            Task {     // typed words go out when the keyboard is back with the app in front, and not before
                for _ in 0..<50 where panel.isKeyWindow { try? await Task.sleep(for: .milliseconds(10)) }
                try? await Task.sleep(for: .milliseconds(60)); tell(d)
            }
            return
        }
        if let h = d["hot"] as? [[Double]] { hot = h.filter { $0.count == 4 }.map { CGRect(x: $0[0], y: $0[1], width: $0[2], height: $0[3]) } }
        if let t = d["typing"] as? Bool, t != panel.typing { panel.typing = t; if t { panel.makeKeyAndOrderFront(nil); panel.makeFirstResponder(web) } else { panel.back() } }
        if let g = d["glass"] as? [[Double]], !alone { pour(g) }
        if let b = d["busy"] as? Bool { busy = b; if !b { pour([]); panel.orderOut(nil) } }
        if hot.isEmpty { pump?.cancel(); pump = nil; panel.ignoresMouseEvents = true } else if pump == nil { follow() }
    }
    /// Lays the blur under the glass of the page. Each pane (the card, the sign, the field, the line about the work, the notes) is x, y, width, height, the bend of its corners, how visible it is and 1 for white glass, or empty when it is away. The page tells it in every frame while a pane moves or fades, so nothing is animated here.
    private func pour(_ panes: [[Double]]) {
        while blurs.count < min(panes.count, 40) {
            let v = NSVisualEffectView(); v.material = .fullScreenUI; v.blendingMode = .behindWindow; v.state = .active; v.isHidden = true
            floor.addSubview(v, positioned: .below, relativeTo: sheet); blurs.append(v); bends.append(0); whites.append(nil)
        }
        for (i, v) in blurs.enumerated() {
            guard i < panes.count, panes[i].count >= 6 else { v.isHidden = true; continue }
            let p = panes[i], white = p.count > 6 && p[6] > 0; v.frame = CGRect(x: p[0], y: p[1], width: p[2], height: p[3]); v.alphaValue = p[5]; v.isHidden = false
            if p[4] != bends[i] { bends[i] = p[4]; v.maskImage = Self.rounded(p[4]) }
            if white != whites[i] { whites[i] = white; v.appearance = NSAppearance(named: white ? .aqua : .darkAqua) }
        }
    }
    /// A small picture with round corners. Only its middle is stretched, so the corners stay round at every size.
    private static func rounded(_ r: Double) -> NSImage {
        let i = NSImage(size: NSSize(width: 2 * r + 1, height: 2 * r + 1), flipped: false) { NSColor.black.setFill(); NSBezierPath(roundedRect: $0, xRadius: r, yRadius: r).fill(); return true }
        i.capInsets = NSEdgeInsets(top: r, left: r, bottom: r, right: r); i.resizingMode = .stretch; return i
    }
    /// The page hears where the mouse is, and only a mouse over something clickable is taken from the app below.
    private func follow() {
        pump = Task { [weak self] in
            var was = CGPoint.zero
            while !Task.isCancelled, let self {
                let m = NSEvent.mouseLocation, p = CGPoint(x: m.x - self.panel.frame.minX, y: self.panel.frame.maxY - m.y)
                if p != was { was = p; self.call("stage.mouse(\(p.x),\(p.y))") }
                let free = self.away || !self.hot.contains { $0.contains(p) }     // what nobody sees takes no click
                if self.panel.ignoresMouseEvents != free { self.panel.ignoresMouseEvents = free }
                let pause = max(16, min(120, Int(self.away(p) / 6)))     // from far away it looks less often, and still in time for the fastest hand: that one makes six points in a thousandth of a second
                try? await Task.sleep(for: .milliseconds(pause), tolerance: .milliseconds(pause / 4))
            }
        }
    }
    /// How far the mouse is from the next thing that can be clicked. 0 as well while the page wants to hear of every movement, which it says with a place of no size.
    private func away(_ p: CGPoint) -> Double {
        hot.map { $0.width <= 0 ? 0 : hypot(max($0.minX - p.x, 0, p.x - $0.maxX), max($0.minY - p.y, 0, p.y - $0.maxY)) }.min() ?? 0
    }
}

/// Control and Space held down: then everything said is for Jarvis, without its name. Only tapped they open the field to type in, so it also tells for how long they were held.
/// macOS hands these two keys over, so it needs no permission and sees no other key.
final class TalkKey: @unchecked Sendable {
    var held: (Bool, Double) -> Void = { _, _ in }
    private var key: EventHotKeyRef?, handler: EventHandlerRef?, since = 0.0
    func on() {
        guard key == nil else { return }
        if handler == nil {
            var kinds = [kEventHotKeyPressed, kEventHotKeyReleased].map { EventTypeSpec(eventClass: OSType(kEventClassKeyboard), eventKind: UInt32($0)) }
            InstallEventHandler(GetApplicationEventTarget(), { _, e, me in
                let k = Unmanaged<TalkKey>.fromOpaque(me!).takeUnretainedValue(), on = GetEventKind(e) == UInt32(kEventHotKeyPressed), t = GetEventTime(e)
                if on { k.since = t }
                k.held(on, on ? 0 : t - k.since); return noErr
            }, 2, &kinds, Unmanaged.passUnretained(self).toOpaque(), &handler)
        }
        RegisterEventHotKey(UInt32(kVK_Space), UInt32(controlKey), EventHotKeyID(signature: 0x564A5256, id: 1), GetApplicationEventTarget(), 0, &key)
    }
    func off() { if let key { UnregisterEventHotKey(key) }; key = nil }
}

/// The button of Jarvis in the menu bar, as near to the Wi-Fi symbol as macOS lets an app go: a plain J while it sleeps, a white one on orange while it is awake. One click wakes it, one click closes it.
@MainActor final class Mark: NSObject {
    var pressed: () -> Void = {}
    private var item: NSStatusItem?, awake: Bool?
    private let place = "NSStatusItem Preferred Position Item-0"     // the name that macOS gives the first sign of an app. It reads this place at the moment the sign is made, so the sign gets no name of its own afterwards

    func show(awake now: Bool) {
        if item == nil {
            // macOS notes for each sign how far it is from the right edge of the screen, and puts them in that order, but its own (battery, Control Centre, Wi-Fi) always stand right of those of other apps. So the smallest number is the place directly left of them. It is only asked for the first time: where its owner drags it later, with the command key, it stays.
            let d = UserDefaults.standard
            if d.object(forKey: place) == nil { d.set(1, forKey: place) }
            let i = NSStatusBar.system.statusItem(withLength: 26)
            i.button?.target = self; i.button?.action = #selector(press); i.button?.sendAction(on: [.leftMouseUp, .rightMouseUp]); item = i
        }
        guard awake != now else { return }
        awake = now; item?.button?.image = Self.letter(now); item?.button?.toolTip = now ? "Jarvis is awake. One click closes it" : "One click wakes Jarvis"
    }
    /// macOS forgets the place together with the sign, so it is noted again.
    func hide() { guard let item else { return }; let d = UserDefaults.standard, was = d.object(forKey: place); NSStatusBar.system.removeStatusItem(item); if let was { d.set(was, forKey: place) }; self.item = nil; awake = nil }
    @objc private func press() { if NSApp.currentEvent?.clickCount ?? 1 < 2 { pressed() } }     // a double click is one click too

    /// Where it stands: its left side and its width, counted from the left.
    var spot: CGRect? { item?.button?.window.map { $0.frame } }
    /// Whether its owner can see it right now. A full menu bar hides signs behind the notch, and a window that fills the whole screen takes the menu bar away. The signs are windows of the Control Center, so it looks for one that is really there at this place.
    var seen: Bool {
        guard let r = spot, r.width > 0, let s = NSScreen.screens.first, r.minX >= (s.auxiliaryTopRightArea?.minX ?? s.frame.minX) - 1, r.maxX <= s.frame.maxX + 4 else { return false }
        return (CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String: Any]] ?? []).contains {
            guard $0[kCGWindowLayer as String] as? Int == Int(CGWindowLevelForKey(.statusWindow)), let b = $0[kCGWindowBounds as String] as? [String: Double], let x = b["X"], let w = b["Width"], b["Height"] ?? 99 < 60 else { return false }
            return x - 1 <= r.midX && r.midX <= x + w + 1
        }
    }
    private static func letter(_ awake: Bool) -> NSImage {
        let i = NSImage(size: NSSize(width: 18, height: 18), flipped: false) { r in
            let plain = NSFont.systemFont(ofSize: awake ? 12.5 : 15.5, weight: .bold), font = plain.fontDescriptor.withDesign(.rounded).flatMap { NSFont(descriptor: $0, size: 0) } ?? plain
            if awake { NSColor(srgbRed: 0.91, green: 0.45, blue: 0.27, alpha: 1).setFill(); NSBezierPath(ovalIn: r.insetBy(dx: 0.5, dy: 0.5)).fill() }
            let t = NSAttributedString(string: "J", attributes: [.font: font, .foregroundColor: awake ? NSColor.white : .black]), z = t.size()
            t.draw(at: NSPoint(x: r.midX - z.width / 2, y: r.midY - z.height / 2)); return true
        }
        i.isTemplate = !awake; i.accessibilityDescription = "Jarvis"; return i     // the plain one takes the colour of the menu bar
    }
}

@MainActor final class App: NSObject, NSApplicationDelegate {
    private let talk = TalkKey()
    private let mark = Mark()
    /// How many programs listen for the two keys. Without one the keys do what they always did.
    var talkers = 0 { didSet { talk.held = { [weak self] on, held in MainActor.assumeIsolated { self?.tell(["ev": "talk", "on": on, "held": held]) } }; if talkers > 0 { talk.on() } else { talk.off() } } }
    private var line: Line?, ears: [Int: ([String: Any]) -> Void] = [:], next = 0
    lazy var front = Overlay(level: Int(CGWindowLevelForKey(.screenSaverWindow))) { [weak self] in self?.tell($0) }
    lazy var desk: Overlay = { let o = Overlay(level: Int(CGWindowLevelForKey(.desktopIconWindow)) - 1) { _ in }; o.keep(front.alone, away: front.away); below = o; return o }()
    private weak var below: Overlay?     // the one on the wallpaper, once somebody has drawn there

    func applicationDidFinishLaunching(_: Notification) {
        if let id = Bundle.main.bundleIdentifier, NSRunningApplication.runningApplications(withBundleIdentifier: id).count > 1 { return NSApp.terminate(nil) }
        NSWorkspace.shared.notificationCenter.addObserver(forName: NSWorkspace.screensDidWakeNotification, object: nil, queue: .main) { [weak self] _ in MainActor.assumeIsolated { self?.front.woke(); self?.below?.woke() } }
        mark.pressed = { [weak self] in self?.tell(["ev": "jarvis", "what": "stop"]) }
        let line = Line("stage.sock") { [self] in serve($0, self) }
        do { try line.start(); self.line = line } catch { NSLog("Voyage Stage: \(error.localizedDescription)") }
    }
    func applicationShouldTerminateAfterLastWindowClosed(_: NSApplication) -> Bool { false }
    func tell(_ e: [String: Any]) { for ear in ears.values { ear(e) } }
    func listen(_ ear: @escaping ([String: Any]) -> Void) -> Int { next += 1; ears[next] = ear; return next }
    func unlisten(_ n: Int) { ears[n] = nil; if ears.isEmpty { mark.hide() } }     // a button that nobody hears is no button

    func handle(_ q: [String: Any]) async -> [String: Any] {
        do {
            switch q["op"] as? String ?? "" {
            case "hello": let f = NSScreen.screens.first?.frame ?? .zero; return ["ok": true, "mask": front.mask, "away": front.away, "button": mark.spot.map { [Int($0.minX), Int($0.width)] } ?? [], "seen": mark.seen, "size": [Int(f.width), Int(f.height)], "bar": Int(f.maxY - (NSScreen.screens.first?.visibleFrame.maxY ?? f.maxY))]
            case "page":
                // Two of them are for this app and not for the page, and they come before everything that is drawn with them: `private`, whether others may see this screen, and `button`, the sign in the menu bar.
                let all = q["cmds"] as? [Any] ?? []; func last(_ a: String) -> [String: Any]? { all.compactMap { $0 as? [String: Any] }.last { $0["a"] as? String == a } }
                if let mine = last("private") { for o in [front, below].compactMap({ $0 }) { o.keep(mine["on"] as? Bool == true, away: mine["away"] as? Bool == true) } }
                if let b = last("button"), !ears.isEmpty { mark.show(awake: b["awake"] as? Bool == true) }
                return ["ok": true, "out": try await (q["desk"] as? Bool == true ? desk : front).run(all.filter { !["private", "button"].contains(($0 as? [String: Any])?["a"] as? String ?? "") }) ?? NSNull()]
            case "reload": front.load(); if q["desk"] as? Bool == true { desk.load() }; return ["ok": true]
            case "quit": Task { NSApp.terminate(nil) }; return ["ok": true]
            default: return ["error": "FAILED", "why": "I do not know that request"]
            }
        } catch { return ["error": "FAILED", "why": ((error as NSError).userInfo["WKJavaScriptExceptionMessage"] as? String) ?? error.localizedDescription] }
    }
}

private final class Box: @unchecked Sendable { var out: [String: Any] = [:] }

func serve(_ peer: Peer, _ app: App) {
    func wait(_ work: @escaping @Sendable @MainActor () async -> Void) {
        let done = DispatchSemaphore(value: 0)
        Task { @MainActor in await work(); done.signal() }
        done.wait()
    }
    while let q = peer.next() {
        let box = Box()
        switch q["op"] as? String {
        case "listen":
            var id = 0
            peer.send(["ok": true])
            let talk = q["talk"] as? Bool == true ? 1 : 0
            DispatchQueue.main.sync { MainActor.assumeIsolated { id = app.listen { peer.send($0) }; app.talkers += talk } }
            while peer.next() != nil {}
            DispatchQueue.main.sync { MainActor.assumeIsolated { app.unlisten(id); app.talkers -= talk } }
            return
        default:
            wait { box.out = await app.handle(q) }
            guard peer.send(box.out) else { return }
        }
    }
}

MainActor.assumeIsolated {
    let app = App()
    NSApplication.shared.delegate = app
    NSApplication.shared.setActivationPolicy(.accessory)
    withExtendedLifetime(app) { NSApplication.shared.run() }
}
