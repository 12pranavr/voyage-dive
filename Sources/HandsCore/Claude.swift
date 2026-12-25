import CoreGraphics
import Foundation

/// The narrow way Jarvis deals with Claude. It looks and scrolls, opens a chat, writes into the message box, and sends what the owner has seen and said yes to.
/// Claude takes every message as the owner's own word, and its questions give it leave to work this Mac. So what is not named here is refused: every other button, every menu and every key.
public enum Claude {
    /// Whether the owner's own wish behind this request names Claude. Without it Claude's app is as closed as a permission window and not even read, because what the owner says in front of it is meant for Claude.
    /// It belongs to one request and to the tasks that request starts. Several run at the same time, so it is no setting, and where nobody passed it on it is off.
    @TaskLocal public static var wanted = false
    /// What Jarvis says when it is asked for more: "in Claude …".
    public static let limits = "I only look, scroll, open a chat, write into the message box and press Send. The rest is for you alone"
    public static func app(_ bundle: String) -> Bool { bundle.lowercased() == "com.anthropic.claudefordesktop" }
    /// Claude in a browser, by the address of the page.
    public static func page(_ address: String) -> Bool {
        guard let u = URLComponents(string: address) else { return address.localizedCaseInsensitiveContains("claude.ai") }
        let host = (u.host ?? "").lowercased().split(separator: ".").suffix(2).joined(separator: "."), first = u.path.split(separator: "/").first?.lowercased() ?? ""
        return host == "claude.ai" || (host == "claude.com" && ["new", "chat", "chats", "code", "cowork", "epitaxy", "project", "projects", "task", "tasks", "session", "sessions", "recents", "settings", "artifact", "artifacts"].contains(first))
    }
    /// A page of Claude itself, by the innermost address around a thing. What somebody made and Claude only shows, such as an artifact or a preview, has an address of its own.
    public static func own(_ address: String, app: Bool) -> Bool { page(address) || (app && inside.finds(address)) }
    private static let inside = Pattern(#"(?i)^(?:file:///Applications/Claude\.app/Contents/|app://)"#, broken: false)

    // What Claude says when it wants something from its owner, and the buttons that stand only in such a question. The names are those of its own interface, December 2026.
    private static let wants = Pattern(#"(?i)^\W*(?:allow claude to\b|claude (?:wants|needs|would like|is asking|requests)\b|claude['’]s request to\b|do you want (?:to (?:proceed|allow|approve|run|make this|create)|claude to)\b|permission (?:required|requested|request|needed)\b|send turns on after you answer\b)"#)
    private static let answers = Pattern(#"(?i)^\W*(?:\d{1,2}\W+)?(?:always (?:allow|approve)\b.{0,60}|accept(?: (?:plan|once|all|and\b.{0,40}))?|(?:trust|grant|authori[sz]e)\b.{0,50}|proceed|keep planning|yes|no)\W*$"#)
    /// Whether this thing says that Claude is asking the owner something: leave to do a thing, trust in a folder, a plan to agree to. Then nothing at all is done in that window.
    public static func asks(_ target: Target) -> Bool {
        guard target.role != "link", !target.isField, target.label.split(separator: " ").count < 16 else { return false }
        let label = Safety.read(target).label
        // Whatever it is drawn as, a thing to press with such a name counts. Plain words count only when they are the question itself: an answer of Claude's can say "yes" as well.
        return wants.finds(label) || (!["text", "icon"].contains(target.role) && (answers.finds(label) || Safety.permission(Target(role: "button", label: label))))
    }

    private static let forMessages = Pattern(#"(?i)\b(?:prompt to claude|messages?|repl(?:y|ies)|ask claude|ask a question|ask anything|describe a task|help you|for commands|follow[- ]?up)\b"#, broken: false)
    private static let forOther = Pattern(#"(?i)\b(?:search|find|filter|instructions?|preferences|settings?|(?:re|user|file|first|last|full|display|nick)?-?name|feedback|comments?|title|description|edit|folder|path|url|address|e-?mail|terminal|shell|console|command line|pass ?(?:word|code|phrase)|code from|api key|token|about|to change|artifact|github)\b"#)
    /// The box for the next message among the fields of Claude's own page, or nil when nobody can tell which one it is.
    public static func box(_ fields: [Target]) -> Int? {
        let named = fields.indices.filter { ["textarea", "field"].contains(fields[$0].role) && forMessages.finds(fields[$0].label) && !forOther.finds(fields[$0].label) }
        return named.count == 1 ? named[0] : named.isEmpty && fields.count == 1 && fields[0].role == "textarea" && Router.key(fields[0].label).isEmpty ? 0 : nil
    }
    /// The button that sends what stands in the message box, by its name and by its place next to that box.
    public static func sends(_ t: Target, box: Target) -> Bool {
        t.role == "button" && Safety.hit(#"(?i)^\W*send(?: (?:message|prompt|reply))?(?:\W+(?:enter|return))?\W*$"#, Safety.read(t).label)
            && !box.rect.isEmpty && !t.rect.isEmpty && box.rect.insetBy(dx: -80, dy: -150).contains(CGPoint(x: t.rect.midX, y: t.rect.midY))
    }

    private static let fresh = Pattern(#"(?i)^\W*(?:start )?(?:an? )?new (?:chat|session|task|conversation)(?: in .{1,60})?(?:\W+(?:(?:ctrl|control|cmd|command|shift|alt|option)\W+)*[a-z0-9])?\W*$"#, broken: false)
    private static let down = Pattern(#"(?i)^\W*(?:scroll|jump|go) to (?:the )?(?:bottom|end|latest|newest)(?: messages?)?\W*$"#, broken: false)
    /// Where a new chat and an old one are. The number of a chat has a digit in it, a page such as "scheduled" has none.
    private static let home = #"(?i)^(?:https?://(?:[^/?#]*[@.])?claude\.(?:ai|com)(?::\d+)?|app://[^/?#]*)"#
    private static let start = Pattern(home + #"/(?:new|(?:chat|task|code|cowork|epitaxy)(?:/new)?)/?$"#, broken: false), old = Pattern(home + #"/(?:chat|task|code|cowork|epitaxy|sessions?)/(?=[^/?#]*\d)[a-z0-9_-]{8,}/?$"#, broken: false)
    /// Names in the list at the side that do more than open a chat, or could.
    private static let commands = Pattern(#"(?i)^\W*(?:more|options?|menu|open|close|hide|show|toggle|collapse|expand|delete|archive|unarchive|rename|unpin|pin|unstar|star|share|export|import|move|remove|select|sort|filter|group|view|settings?|preferences|customi[sz]e|connect\w*|integrations?|extensions?|plug-?ins?|skills?|projects?|artifacts?|files?|folders?|search|find|profile|account|sign|log|upgrade|get|invite|plans?|models?|modes?|effort|opus|sonnet|haiku|fable|allow|approve|accept|deny|decline|trust|grant|reject|run|stop|cancel|continue|yes|no|ok|okay|permissions?|bypass|auto|ask|help|what['’]s new|download|update|install|relaunch|restart|quit|schedul\w*|dispatch|routines?|code|cowork|chats?|home|recents?|all|new|back|next|previous|notifications?|usage|language|theme|dismiss|undo|retry|send|submit|enable|turn|let|give|keep|take|start|pause|resume|teleport|add|create|upload|attach)\b|\b(?:settings|account|(?:free|pro|max|team|enterprise) plan)\b"#)
    /// What only opens something: a new chat, an old one from the list at the side, or the end of this one. `address` is where a link leads, `listed` says that the thing stands in that list.
    public static func opens(_ target: Target, address: String?, listed: Bool, app: Bool) -> Bool {
        let t = Safety.read(target)
        guard !t.isField, !t.label.isEmpty else { return false }
        // A link is told by where it leads, because any words can stand on it.
        if let address { return (app || page(address)) && (old.finds(address) || (fresh.finds(t.label) && start.finds(address))) }
        guard !["link", "popup", "menu", "menuitem", "checkbox", "disclosure"].contains(t.role) else { return false }
        if fresh.finds(t.label) || down.finds(t.label) { return true }
        return listed && !commands.finds(t.label) && !asks(t) && Safety.check(.click(1), target: t, focus: nil, bundle: "claude", drafting: false) == .allow
    }

    /// Keys that only the browser around the page gets: another tab or window, the address bar.
    public static func tabs(_ keys: [String]) -> Bool {
        let with = Set(keys.dropLast())
        return switch keys.last { case "t", "l", "n": with == ["cmd"]; case "tab": with == ["ctrl"] || with == ["ctrl", "shift"]; default: false }
    }

    /// Why these words are not written to Claude. Nil means that they may be.
    public static func refuses(_ text: String) -> String? {
        // A key alone, such as 1 or y, is how its questions are answered.
        if text.count < 2 { return text.isEmpty ? "there is nothing to write" : "one sign alone could answer a question of Claude" }
        if text.count > 4000 { return "that is too long for the owner to check" }
        if text.contains(where: \.isNewline) || text.contains("\t") { return "it has to be one line without line breaks, because those keys could send it or answer a question" }
        if text.unicodeScalars.contains(where: { $0.properties.generalCategory == .control || ($0.properties.generalCategory == .format && ![0x200C, 0x200D].contains($0.value)) }) { return "there is something invisible in it" }
        if let first = text.first, "/!#@&".contains(first) { return "a message that begins with \(first) is a command there" }
        return nil
    }
    /// Words that agree to something or ask for something risky. Somebody else could want them said in the owner's name, so then a bare "yes" is not enough.
    public static func agrees(_ text: String) -> Bool {
        Safety.heavy(text) || Safety.hit(#"(?i)\b(?:yes|yeah|yep|yup|ok(?:ay)?|sure|go (?:on|ahead|for it)|proceed|continue|carry on|approved?|allow(?:ed)?|accept(?:ed)?|confirm(?:ed)?|agreed?|granted?|do (?:it|that|this|so)|permission|haan?|ja|oui|si|tak|ano)\b"#, text)
    }
    /// A text in small parts, so that the place of the cursor can be looked at before each one. A page takes a part for one key: the last sign in it.
    /// So apart from the very end no part ends with a sign that could answer a question, such as a digit, a space, or the y of yes, and no part is a single sign.
    public static func pieces(_ text: String) -> [String] {
        var out: [String] = [], left = Array(text)
        func calm(_ c: Character) -> Bool { c.isLetter && !"ynadrs".contains(c.lowercased()) }
        while true {
            // Sixteen units of text go into one press of a key.
            var size = 0, most = 0
            for c in left { size += c.utf16.count; if size > 16 { break }; most += 1 }
            guard most < left.count else { return left.isEmpty ? out : out + [String(left)] }
            most = max(1, min(most, left.count - 3))
            let end = most > 3 ? (2..<most).last { calm(left[$0]) } ?? most - 1 : most - 1
            out.append(String(left[...end])); left.removeFirst(end + 1)
        }
    }
}
