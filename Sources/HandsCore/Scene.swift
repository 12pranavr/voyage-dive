import Foundation

/// What was in front when a question came up: the page, the window's name, who the chat is with and the words that wait to be sent.
/// After the yes it must still be the same, or the yes was for something else.
public struct Scene: Equatable, Sendable {
    private let page: String, title: [Substring], partner: String?, words: [String]

    /// `browser`: there the name of the window is the name of the page, and pages change it all the time to be noticed ("Rohan sent you a message").
    public init(address: String?, title: String, partner: String?, fields: [(Target, String)], browser: Bool) {
        page = Self.place(address ?? "")
        // Counts and small marks come and go by themselves: "Inbox (12)", "Film — Edited".
        self.title = browser ? [] : Router.key(title).split(separator: " ").filter { !$0.allSatisfy(\.isNumber) && !["edited", "unread", "new", "message", "messages", "notification", "notifications", "item", "items", "saved", "saving", "typing", "online"].contains($0) }
        self.partner = partner
        // A line without a letter is a number of the program, such as the time code of a film that runs on.
        words = fields.filter { f in !Safety.looksUp(f.0) && (f.0.role == "textarea" || f.1.contains { $0.isLetter || !$0.isASCII }) }.map { $0.1.trimmingCharacters(in: .whitespacesAndNewlines) }.filter { !$0.isEmpty }
    }

    /// An address without what a page changes by itself while somebody writes or watches. Gmail names the open draft in it, a film its second.
    public static func place(_ address: String) -> String {
        guard let u = URLComponents(string: address), let host = u.host?.lowercased() else { return address }
        let own = Set(["compose", "t", "time_continue", "pli", "authuser", "ts", "si"])
        let query = (u.queryItems ?? []).filter { !own.contains($0.name) && !$0.name.hasPrefix("utm_") }.map { "\($0.name)=\($0.value ?? "")" }.sorted().joined(separator: "&")
        let path = u.path.hasSuffix("/") ? String(u.path.dropLast()) : u.path
        return host + path + "?" + query + "#" + (u.fragment ?? "").split(separator: "?", omittingEmptySubsequences: false)[0]
    }
}

/// A box in front that wants an answer, such as "Delete these photos?". A key can press one of its buttons, in every app, and "OK" means what the box says.
public struct Choice: Equatable, Sendable {
    public let buttons: [String], main: String?, says: String
    /// On a web page Return presses what has the cursor. A box of the Mac has a main button, also when it does not tell which.
    private let web: Bool
    public init(buttons: [String], main: String?, says: [String], web: Bool = false) { self.buttons = buttons; self.main = main; self.says = String(says.joined(separator: " ").prefix(400)); self.web = web }
    /// What a button agrees to. With nothing to choose, an "OK" only closes a box that tells something.
    public func said(to button: String) -> String { buttons.count < 2 && Safety.closes(button) ? "" : told }
    /// Never empty: a box whose words nobody can read is still a box.
    public var told: String { says.isEmpty ? buttons.joined(separator: " / ") + " ?" : says }

    /// Keys that can press a button of a box or choose in a menu at all. For every other key nobody has to look.
    public static func presses(_ keys: [String], _ focus: Target?) -> Bool {
        guard let last = Keys.same(keys).last else { return false }
        return ["return", "space"].contains(last) || (["delete", "forwarddelete"].contains(last) && keys.contains("cmd")) || (last.count == 1 && (focus?.isField != true || keys.contains("cmd")))
    }
    private func serious(_ button: String) -> Bool { Safety.check(.click(1), target: Target(role: "button", label: button), focus: nil, bundle: "box", said: said(to: button)) != .allow }

    /// The buttons that these keys may press. Nobody can always tell which one it is, so there can be several.
    public func pressed(by keys: [String], focus: Target?) -> [String] {
        guard let last = Keys.same(keys).last else { return [] }
        let with = Set(keys.dropLast()), held = focus.flatMap { $0.isField ? nil : buttons.contains($0.label) ? $0.label : nil }
        switch last {
        case "return":
            if focus?.role == "textarea", with.isDisjoint(with: ["cmd", "ctrl"]) { return [] }     // a new line
            return [main, held].compactMap { $0 } + (main == nil && !web ? buttons.filter { $0 != held && serious($0) } : [])
        case "space": return held.map { [$0] } ?? []
        case "delete", "forwarddelete": return with.contains("cmd") && !web ? buttons.filter(serious) : []
        // "d" and command D are "Don't Save", in some apps "y" is "Yes".
        default: return !web && last.count == 1 && (focus?.isField != true || with.contains("cmd")) ? buttons.filter { Router.key($0).hasPrefix(last) } : []
        }
    }
}
