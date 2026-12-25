import AppKit
import HandsCore
import ScreenCaptureKit

/// The live eyes: a small stream that only tells where something changed and when. It opens with the first question and closes by itself 20 seconds after the last one,
/// so that the next step does not have to wait for it. No picture is kept but the last one, which the next is compared with.
@MainActor final class Motion {
    private let may: () -> Bool, notes = Notes()
    private var live: Live?, shown = Set<pid_t>(), screen = CGRect.zero, until = 0.0, guardian: Task<Void, Never>?, opening: Task<Void, Error>?
    /// `may`: the owner still allows it. Asked again and again while the stream is open.
    init(_ may: @escaping () -> Bool) { self.may = may }
    private var now: Double { ProcessInfo.processInfo.systemUptime }

    /// Waits until the window in front has changed and rests again. `seen` is false when the eyes only opened after the step, so nobody knows what happened in between.
    func rest(_ f: Front, since: Double, quiet: Double, first: Double, most: Double, loading: (Front) async -> Bool) async throws -> [String: Any] {
        until = now + most + 20
        let place = Self.window(f.pid)
        try await open(f.pid, at: place)
        let began = now
        var window = place, looked = now, loads = false, asked = 0.0, out: Calm.Rest?
        while out == nil {
            if Front.current()?.pid != f.pid, let other = Front.current() {
                // The step brought another app to the front: that is the window that counts now.
                try await open(other.pid, at: Self.window(other.pid)); window = Self.window(other.pid)
            } else if now - looked > 0.1 { window = Self.window(f.pid); looked = now }
            let rect = window ?? screen, (all, start) = notes.all()
            // Before the first picture nothing is known. Then the time counts from there.
            if let start {
                out = Calm.judge(all, window: rect, since: max(since, start), now: now, quiet: quiet, first: first, most: max(0, most - max(0, start - since)))
                // Only asked when the window seems to rest, because it takes a moment.
                if out?.still == true, now - since < most {
                    if now - asked > 0.1 { loads = await loading(Front.current() ?? f); asked = now }
                    if loads { out = Calm.judge(all, window: rect, since: max(since, start), now: now, quiet: quiet, first: first, most: max(0, most - max(0, start - since)), loading: true) }
                }
            } else if now - began > max(most, 1) { out = Calm.Rest(changed: false, still: false) }
            if out == nil { try await sleepMS(12) }
        }
        until = now + 20
        return ["ok": true, "changed": out!.changed, "still": out!.still, "ms": Int((now - since) * 1000), "seen": (notes.all().start ?? .infinity) <= since + 0.02]
    }

    /// The front window of an app, without asking the app.
    static func window(_ pid: pid_t) -> CGRect? {
        let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
        return list.lazy.filter { $0[kCGWindowOwnerPID as String] as? pid_t == pid && $0[kCGWindowLayer as String] as? Int == 0 }
            .compactMap { ($0[kCGWindowBounds as String] as? NSDictionary).flatMap { CGRect(dictionaryRepresentation: $0) } }.first { $0.width > 40 && $0.height > 40 }
    }

    /// Opens the stream, or opens it anew when the app in front is not in it yet or its window is on another screen.
    private func open(_ pid: pid_t, at window: CGRect?) async throws {
        if live != nil, shown.contains(pid), window.map({ screen.contains(CGPoint(x: $0.midX, y: $0.midY)) }) ?? true { return }
        if let opening { try await opening.value; if live != nil, shown.contains(pid) { return } }
        let task = Task {
            live?.stop(); live = nil
            let all = try await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: true), middle = window.map { CGPoint(x: $0.midX, y: $0.midY) }
            guard let d = all.displays.first(where: { d in middle.map { d.frame.contains($0) } ?? false }) ?? all.displays.first else { throw Miss("there is no screen") }
            // Only programs that may be seen, and none of Jarvis's own, so its drawings never count as something that moves. A program that starts later is not in the pictures until it is asked about.
            let apps = all.applications.filter { !Policy.unseen($0.bundleIdentifier) && !$0.bundleIdentifier.hasPrefix("in.voyage.") }
            let area = d.frame, notes = notes
            notes.clear(area)
            live = try await Live(d, apps, area: area, scale: min(1, 480 / area.width), fps: 30, see: { notes.see($0, $1) }, lost: { _ in Task { @MainActor in self.close() } })
            screen = area; shown = Set(apps.map(\.processID)).union([pid])
        }
        opening = task
        defer { opening = nil }
        try await task.value
        guard guardian == nil else { return }
        guardian = Task { [weak self] in
            while let self, !Task.isCancelled, self.may(), self.now < self.until { try? await sleepMS(250) }
            if !Task.isCancelled { self?.close() }
        }
    }
    func close() { live?.stop(); live = nil; shown = []; guardian?.cancel(); guardian = nil; notes.clear(.zero) }

    /// What changed in the last seconds, written down by the stream.
    private final class Notes: @unchecked Sendable {
        private let lock = NSLock()
        private var differ = Differ(), list: [Calm.Change] = [], area = CGRect.zero, start: Double?
        func clear(_ r: CGRect) { lock.withLock { differ = Differ(); list = []; area = r; start = nil } }
        func see(_ p: Dots, _ at: Double) {
            lock.withLock {
                guard area.width > 0 else { return }
                guard let parts = differ.parts(p, area: area) else { start = at; return }
                if !parts.isEmpty { list.append(Calm.Change(at: at, parts: parts)) }
                list.removeAll { $0.at < at - 12 }
            }
        }
        func all() -> (list: [Calm.Change], start: Double?) { lock.withLock { (list, start) } }
    }
}
