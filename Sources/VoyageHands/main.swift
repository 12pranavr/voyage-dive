import AppKit
import Combine
import HandsCore
import SwiftUI

/// A see-through panel that may lie over the menu bar and never takes the keyboard.
final class Pane: NSPanel {
    init(_ level: NSWindow.Level) {
        super.init(contentRect: .zero, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        isOpaque = false; backgroundColor = .clear; self.level = level; hasShadow = false; isReleasedWhenClosed = false; hidesOnDeactivate = false; ignoresMouseEvents = true
        collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .stationary, .ignoresCycle]
    }
    override func constrainFrameRect(_ r: NSRect, to _: NSScreen?) -> NSRect { r }
    override var canBecomeKey: Bool { false }
}
/// The island never becomes the active window, so its buttons must take the very first click.
final class FirstClick<V: View>: NSHostingView<V> { override func acceptsFirstMouse(for _: NSEvent?) -> Bool { true } }

@MainActor final class App: NSObject, NSApplicationDelegate, NSMenuDelegate {
    let hands = Hands()
    private var item: NSStatusItem!, line: Line?, bag = Set<AnyCancellable>(), monitor: Any?, setup: NSWindow?
    private let island = Pane(NSWindow.Level(Int(CGWindowLevelForKey(.screenSaverWindow)) + 2)), glow = Pane(NSWindow.Level(Int(CGWindowLevelForKey(.screenSaverWindow)) + 1))
    private let sheets = [Sheet(), Sheet()]; private var misses = [0, 0]     // what the sign and the glow lie in, and how often in a row the mask over them had no frame
    private var islandView: FirstClick<Island>?, glowView: NSHostingView<Glow>?, hot = CGRect.zero, hover: Task<Void, Never>?, seen: (Bool, Bool, Bool, Bool)?, asked = false

    func applicationDidFinishLaunching(_: Notification) {
        if let id = Bundle.main.bundleIdentifier, NSRunningApplication.runningApplications(withBundleIdentifier: id).count > 1 { return NSApp.terminate(nil) }
        item = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        item.menu = NSMenu(); item.menu?.delegate = self
        hands.objectWillChange.receive(on: DispatchQueue.main).sink { [weak self] in self?.draw() }.store(in: &bag)
        NotificationCenter.default.publisher(for: NSApplication.didChangeScreenParametersNotification).sink { [weak self] _ in self?.draw() }.store(in: &bag)
        hands.$hidden.removeDuplicates().receive(on: DispatchQueue.main).sink { [weak self] _ in self?.hide() }.store(in: &bag)
        draw(); watch()
        let line = Line("advance.sock") { [hands] in serve($0, hands) }
        do { try line.start(); self.line = line } catch { NSLog("Voyage Advance: \(error.localizedDescription)") }
        Task { [weak self] in while let self { self.check(); self.hands.bare(); self.hide(); try? await sleepMS(1000) } }
    }
    func applicationWillTerminate(_: Notification) { hands.game?.finish("Voyage Advance quit"); hands.eyes.forget() }

    // MARK: set-up

    /// Shows the set-up window until both switches are on and the owner said yes, then never again.
    private func check() {
        let now = (AXIsProcessTrusted(), Eyes.open, hands.allowed, asked)
        if let seen, seen == now { return }
        let done = now.0 && now.1 && now.2, first = seen == nil
        seen = now
        if done, setup == nil { return }
        if setup == nil {
            let w = NSWindow(contentRect: .zero, styleMask: [.titled, .closable, .fullSizeContentView], backing: .buffered, defer: false)
            w.titlebarAppearsTransparent = true; w.titleVisibility = .hidden; w.isReleasedWhenClosed = false; w.level = .floating; w.isMovableByWindowBackground = true
            setup = w
        }
        let view = FirstClick(rootView: Setup(hands: now.0, eyes: now.1, allowed: now.2, asked: asked, open: { [weak self] in self?.open($0); self?.check() }, allow: { [weak self] in self?.hands.allow(true, by: NSApp.currentEvent); self?.check() }, again: { [weak self] in self?.restart() }))
        setup?.contentView = view; setup?.setContentSize(view.fittingSize)
        if first { setup?.center(); NSApp.activate(); setup?.makeKeyAndOrderFront(nil) }
        if done { Task { try? await sleepMS(2200); setup?.close(); setup = nil } }
    }
    private func open(_ pane: String) {
        // macOS puts the app on its list and shows its own question. Only the owner can turn the switch.
        if pane == "Privacy_Accessibility" { AXIsProcessTrustedWithOptions(["AXTrustedCheckOptionPrompt": true] as CFDictionary) } else { CGRequestScreenCaptureAccess(); asked = true }
        NSWorkspace.shared.open(URL(string: "x-apple.systempreferences:com.apple.preference.security?\(pane)")!)
    }

    /// macOS gives the eyes only to an app that starts after the switch went on.
    private func restart() {
        let p = Process(); p.executableURL = URL(fileURLWithPath: "/bin/sh"); p.arguments = ["-c", "sleep 0.7; exec /usr/bin/open \"$0\"", Bundle.main.bundlePath]
        if (try? p.run()) != nil { NSApp.terminate(nil) }
    }

    /// Watches for the owner's own hand. macOS only passes on key presses when the permission was there first, so it starts again once it is.
    private func watch() {
        if let monitor { NSEvent.removeMonitor(monitor) }
        monitor = NSEvent.addGlobalMonitorForEvents(matching: [.leftMouseDown, .rightMouseDown, .otherMouseDown, .keyDown, .mouseMoved, .leftMouseDragged]) { [weak self] e in MainActor.assumeIsolated { self?.hands.noticed(e) } }
        guard !AXIsProcessTrusted() else { hands.ready = true; return }
        Task { [weak self] in while !AXIsProcessTrusted() { try? await sleepMS(700) }; self?.watch() }
    }

    // MARK: the sign

    /// On a call the sign and the glow lie under a mask that no capture shows (Veil). They exist so that looking and acting never go unseen by the owner. So a mask that has no frame, which would hide them from the owner as well, is taken away after three seconds, and for that time others may see them.
    private func hide() {
        for (n, w) in [island, glow].enumerated() {
            let s = sheets[n]
            if !hands.hidden || s.veil?.look() == true { misses[n] = 0 } else { misses[n] = misses[n] > 30 ? 0 : misses[n] + 1 }
            let on = hands.hidden && misses[n] < 4
            if on != (s.veil != nil) { s.cover(on); if on { w.orderFrontRegardless() } }     // out of sight it would never get its frame
        }
    }
    private func lay<V: NSView>(_ v: V, in w: NSPanel, _ s: Sheet) -> V { s.wantsLayer = true; w.contentView = s; v.frame = s.bounds; v.autoresizingMask = [.width, .height]; s.addSubview(v); return v }

    private func draw() {
        let say = Saying.of(hands), screen = NSScreen.main ?? NSScreen.screens[0], f = screen.frame
        let quiet = say == nil || hands.hidden     // in a call others see the menu bar as well
        item.button?.title = quiet ? "" : say?.emoji ?? ""
        item.button?.image = quiet ? NSImage(systemSymbolName: hands.paused ? "hand.raised.slash" : "hand.raised.fingers.spread", accessibilityDescription: "Voyage Advance") : nil
        var notch = CGSize.zero, right = f.midX + 330
        if let l = screen.auxiliaryTopLeftArea, let r = screen.auxiliaryTopRightArea { notch = CGSize(width: r.minX - l.maxX, height: screen.safeAreaInsets.top); right = r.minX + Island.room }
        let view = Island(say: say, icon: hands.icon, notch: notch, still: false, place: { [weak self] in self?.hot = $0 }, answer: { [weak self] yes in
            // The click must be the one that just landed on the island.
            guard let self, let e = NSApp.currentEvent, e.window === self.island else { return }
            self.hands.reply(yes, by: e)
        })
        if let islandView { islandView.rootView = view } else { islandView = lay(FirstClick(rootView: view), in: island, sheets[0]) }
        island.setFrame(CGRect(x: right - 660, y: f.maxY - 240, width: 660, height: 240), display: true)
        island.orderFrontRegardless()
        let on = if case .acting = hands.sign { true } else if case .playing = hands.sign { true } else if case .reacting = hands.sign { true } else { false }
        if let glowView { glowView.rootView = Glow(on: on) } else { glowView = lay(NSHostingView(rootView: Glow(on: on)), in: glow, sheets[1]) }
        glow.setFrame(f, display: true)
        if on { glow.orderFrontRegardless() }
        guard say?.question == true else { hover?.cancel(); hover = nil; island.ignoresMouseEvents = true; return }
        // Only the island itself takes clicks. Around it everything stays usable.
        if hover == nil { hover = Task { [weak self] in while !Task.isCancelled, let self { let m = NSEvent.mouseLocation, r = self.island.frame; self.island.ignoresMouseEvents = !self.hot.contains(CGPoint(x: m.x - r.minX, y: r.maxY - m.y)); try? await sleepMS(30) } } }
    }

    func menuNeedsUpdate(_ menu: NSMenu) {
        menu.removeAllItems()
        func add(_ title: String, _ action: Selector?, on: Bool? = nil) { let i = NSMenuItem(title: title, action: action, keyEquivalent: ""); i.target = self; if let on { i.state = on ? .on : .off }; menu.addItem(i) }
        add(AXIsProcessTrusted() ? "Hands: on" : "Switch on hands…", AXIsProcessTrusted() ? nil : #selector(openHands))
        add(Eyes.open ? "Eyes: on" : "Switch on eyes…", Eyes.open ? nil : #selector(openEyes))
        menu.addItem(.separator())
        add("Pause Jarvis", #selector(pause), on: hands.paused)
        add("Jarvis may see and use this Mac", #selector(allow), on: hands.allowed)
        add("Ask before sending, deleting or paying", #selector(asks), on: hands.asks)
        menu.addItem(.separator())
        add("Quit Voyage Advance", #selector(quit))
    }
    @objc func openHands() { open("Privacy_Accessibility") }
    @objc func openEyes() { open("Privacy_ScreenCapture") }
    @objc func pause() { hands.paused.toggle(); draw() }
    @objc func allow() { hands.allow(!hands.allowed, by: NSApp.currentEvent) }
    @objc func asks() { if hands.asks { guard Hands.byHand(NSApp.currentEvent) else { return } }; hands.asks.toggle() }
    @objc func quit() { NSApp.terminate(nil) }
}

private final class Box: @unchecked Sendable { var out: [String: Any] = [:], play: Play? }

/// Serves one caller on its own thread, one request after the other. When the caller goes away, what runs for it is cancelled.
func serve(_ peer: Peer, _ hands: Hands) {
    func wait(_ work: @escaping @Sendable @MainActor () async -> Void) {
        let done = DispatchSemaphore(value: 0)
        let task = Task { @MainActor in await work(); done.signal() }
        while done.wait(timeout: .now() + .milliseconds(80)) == .timedOut { if peer.gone { task.cancel() } }
    }
    while let q = peer.next() {
        let box = Box()
        switch q["op"] as? String {
        case "listen":
            var id = 0
            peer.send(["ok": true])
            let quiet = q["quiet"] as? Bool ?? false
            DispatchQueue.main.sync { MainActor.assumeIsolated { id = hands.listen(quiet: quiet) { peer.send($0) } } }
            while peer.next() != nil {}
            DispatchQueue.main.sync { MainActor.assumeIsolated { hands.unlisten(id) } }
            return
        case "play":
            wait { do { box.play = try await hands.play(q, peer) } catch { box.out = ["error": error is Halt ? "STOPPED" : "FAILED", "why": error.localizedDescription] } }
            guard let play = box.play else { peer.send(box.out); return }
            return play.listen()
        default:
            wait { box.out = await hands.handle(q, peer) }
            guard peer.send(box.out) else { return }
        }
    }
}

let args = CommandLine.arguments
if let i = args.firstIndex(of: "--render"), args.count > i + 1 { MainActor.assumeIsolated { render(to: args[i + 1]) }; exit(0) }
MainActor.assumeIsolated {
    if args.contains("--selftest") { return SelfTest.run() }
    let app = App()
    NSApplication.shared.delegate = app
    NSApplication.shared.setActivationPolicy(.accessory)
    withExtendedLifetime(app) { NSApplication.shared.run() }
}
