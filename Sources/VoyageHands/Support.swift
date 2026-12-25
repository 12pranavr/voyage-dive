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
@MainActor func screenFrames() -> [CGRect] {
    NSScreen.screens.compactMap { ($0.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as? CGDirectDisplayID).map(CGDisplayBounds) }
}
