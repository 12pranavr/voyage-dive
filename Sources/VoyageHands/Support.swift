import AppKit
import HandsCore

struct DiveError: LocalizedError, Equatable {
    let message: String
    var errorDescription: String? { message }
    init(_ message: String) { self.message = message }
}

extension String {
    var trimmed: String { trimmingCharacters(in: .whitespacesAndNewlines) }
    var searchKey: String {
        folding(options: [.diacriticInsensitive, .caseInsensitive], locale: Locale(identifier: "en_US"))
            .components(separatedBy: .punctuationCharacters.union(.whitespacesAndNewlines)).filter { !$0.isEmpty }.joined(separator: " ")
    }
}

func sleepMS(_ milliseconds: Int) async throws { try await Task.sleep(nanoseconds: UInt64(max(0, milliseconds)) * 1_000_000) }

/// The open windows, front to back, with their titles where Jarvis may look, so that it can tell two windows of one app apart.
@MainActor func openWindows() -> [Place] {
    let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
    return Array(list.lazy.compactMap { w -> Place? in
        guard w[kCGWindowLayer as String] as? Int == 0, (w[kCGWindowAlpha as String] as? Double ?? 1) > 0.05,
              let pid = w[kCGWindowOwnerPID as String] as? pid_t, pid != getpid(),
              let bounds = w[kCGWindowBounds as String] as? NSDictionary, let rect = CGRect(dictionaryRepresentation: bounds), rect.width >= 100, rect.height >= 60,
              let app = NSRunningApplication(processIdentifier: pid), app.activationPolicy == .regular else { return nil }
        let open = Policy.stops(app.bundleIdentifier ?? "", .look) == nil
        return Place(app: app.localizedName ?? "App", rect: rect, pid: pid, id: w[kCGWindowNumber as String] as? Int ?? 0, title: open ? Place.told(w[kCGWindowName as String] as? String ?? "") : "")
    }.prefix(14))
}
/// Whether this window is what lies on top at a spot, for places where macOS names nothing.
@MainActor func onTop(_ pid: pid_t, _ frame: CGRect, at p: CGPoint) -> Bool {
    for w in CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? [] {
        guard let bounds = w[kCGWindowBounds as String] as? NSDictionary, let r = CGRect(dictionaryRepresentation: bounds), r.contains(p), (w[kCGWindowAlpha as String] as? Double ?? 1) > 0.05, let owner = w[kCGWindowOwnerPID as String] as? pid_t else { continue }
        let id = NSRunningApplication(processIdentifier: owner)?.bundleIdentifier ?? "", high = w[kCGWindowLayer as String] as? Int ?? 0
        // Jarvis's own drawings and the Dock lie over the whole screen and let every click through.
        if high > 0, id.isEmpty || id.hasPrefix("in.voyage.") || ["com.apple.dock", "com.apple.WindowManager", "com.apple.controlcenter", "com.apple.notificationcenterui"].contains(id) { continue }
        return owner == pid && high == 0 && abs(r.minX - frame.minX) < 4 && abs(r.minY - frame.minY) < 4 && abs(r.width - frame.width) < 4 && abs(r.height - frame.height) < 4
    }
    return false
}
@MainActor func screenFrames() -> [CGRect] {
    NSScreen.screens.compactMap { ($0.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as? CGDirectDisplayID).map(CGDisplayBounds) }
}
