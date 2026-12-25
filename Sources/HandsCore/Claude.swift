import Foundation

/// The narrow way Jarvis deals with Claude. It looks and scrolls, opens a chat, writes into the message box, and sends what the owner has seen and said yes to.
/// Claude takes every message as the owner's own word, and its questions give it leave to work this Mac. So what is not named here is refused: every other button, every menu and every key.
public enum Claude {
    public static func app(_ bundle: String) -> Bool { bundle.lowercased() == "com.anthropic.claudefordesktop" }
    /// Claude in a browser, by the address of the page.
    public static func page(_ address: String) -> Bool { site.finds(address) }
    private static let site = Pattern(#"(?i)^[a-z][a-z0-9+.-]*:/*(?:[^/?#]*[@.])?claude\.(?:ai\.?(?::\d+)?(?:[/?#]|$)|com\.?(?::\d+)?/(?:new|chats?|code|cowork|projects?|tasks?|sessions?|recents|settings|artifacts?)(?:[/?#]|$))"#)
    /// A page of the app itself or of the site, by the innermost address around a thing. What somebody made and only shows in there has another one.
    public static func own(_ address: String, app: Bool) -> Bool { page(address) || (app && Safety.hit(#"(?i)^(?:file://[^?#]*/Claude\.app/Contents/|app://)"#, address)) }

    /// What is said when Claude itself wants something. Its buttons are found by `Safety.permission`.
    private static let wants = Pattern(#"(?i)^\W*(?:allow claude to\b|claude (?:wants|needs|would like|is asking|requests)\b|(?:do you want|would you like) (?:to (?:proceed|allow|approve|run|make|create|let|continue)|claude to)\b|permission (?:required|requested|request|needed)\b|do you trust\b)"#)
    /// Whether Claude is asking the owner something: leave to do a thing, trust in a folder, a plan to agree to. Then nothing at all is done in that window.
    public static func asks(_ all: [Target]) -> Bool {
        all.contains { t in
            if t.role == "link" || t.isField { return false }
            if t.role == "text" { return t.label.split(separator: " ").count < 16 && wants.finds(Safety.read(t).label) }
            // Whatever it is drawn as, a thing to press with such a name counts.
            return Safety.permission(["button", "menu", "popup", "radio", "checkbox"].contains(t.role) ? t : Target(role: "button", label: t.label)) || (t.label.split(separator: " ").count < 16 && wants.finds(Safety.read(t).label))
        }
    }

    private static let forMessages = Pattern(#"(?i)\b(?:prompt|messages?|reply|respond|ask|chat|tasks?|claude|help|describe|follow[- ]?up|queue|steer)\b"#)
    private static let forOther = Pattern(#"(?i)\b(?:search|find|filter|instructions?|preferences|settings?|(?:re|user|file|first|last|full|display|nick)?-?name|feedback|comments?|title|description|edit|folder|path|url|address|e-?mail|terminal|shell|console|command line|password|code from|api key|token)\b"#)
    /// The box for the next message, or nil when nobody can tell which one it is.
    public static func box(_ all: [Target]) -> Int? {
        let fields = all.indices.filter { ["textarea", "field"].contains(all[$0].role) && !forOther.finds(all[$0].label) }
        let named = fields.filter { forMessages.finds(all[$0].label) }, bare = fields.filter { Router.key(all[$0].label).isEmpty && all[$0].role == "textarea" }
        return named.count == 1 ? named[0] : named.isEmpty && bare.count == 1 && fields.count == 1 ? bare[0] : nil
    }
    /// The button that sends, by its name and by its place next to the message box.
    public static func sends(_ t: Target, box: Target) -> Bool {
        t.role == "button" && Safety.hit(#"(?i)^\W*send(?: (?:message|prompt|reply|now|to claude))?(?:\W+(?:enter|return))?\W*$"#, Safety.read(t).label)
            && !box.rect.isEmpty && !t.rect.isEmpty && box.rect.insetBy(dx: -80, dy: -150).contains(CGPoint(x: t.rect.midX, y: t.rect.midY))
    }

    private static let fresh = Pattern(#"(?i)^\W*(?:(?:start|open) )?(?:an? )?new (?:chat|session|task|conversation)(?:\W+(?:(?:ctrl|control|cmd|command|shift|alt|option)\W+)*[a-z0-9])?\W*$"#)
    private static let down = Pattern(#"(?i)^\W*(?:scroll|jump|go) to (?:the )?(?:bottom|end|latest|newest)(?: messages?)?\W*$"#)
    private static let old = Pattern(#"(?i)^[a-z]+:/*(?:[^/?#]*[@.])?claude\.(?:ai|com)/(?:chat|code|cowork|tasks?|sessions?|local|epitaxy)(?:/[a-z_-]+)?/[a-z0-9_-]{8,}/?$"#)
    /// Names in the list at the side that do more than open a chat, or could.
    private static let commands = Pattern(#"(?i)^\W*(?:more|options?|menu|open|close|hide|show|toggle|collapse|expand|delete|archive|rename|unpin|pin|unstar|star|share|export|import|move|remove|select|sort|filter|group|view|settings?|preferences|customi[sz]e|connect\w*|integrations?|extensions?|plug-?ins?|skills?|projects?|artifacts?|files?|folders?|search|find|profile|account|sign|log|upgrade|get|invite|plans?|models?|modes?|effort|opus|sonnet|haiku|fable|allow|approve|accept|deny|decline|trust|reject|run|stop|cancel|continue|yes|no|ok|okay|permissions?|bypass|auto|ask|help|what['’]s new|download|update|install|relaunch|restart|quit|schedul\w*|dispatch|routines?|code|cowork|chats?|home|recents?|all|new|back|next|previous|notifications?|usage|language|theme)\b"#)
    /// What only opens something: a new chat, an old one from the list at the side, or the end of this one. `address` is where a link leads, `listed` says that it stands in that list.
    public static func opens(_ target: Target, address: String?, listed: Bool) -> Bool {
        let t = Safety.read(target)
        guard !t.isField, !t.label.isEmpty else { return false }
        // A link is told by where it leads. "New chat" can be written on any.
        if let address { return old.finds(address) || (fresh.finds(t.label) && page(address) && !address.contains(where: { "?#".contains($0) })) }
        guard t.role != "link" else { return false }
        if fresh.finds(t.label) || down.finds(t.label) { return true }
        return listed && !commands.finds(t.label) && !Safety.permission(t) && Safety.check(.click(1), target: t, focus: nil, bundle: "claude", drafting: false) == .allow
    }

    /// Why these words are not written to Claude. Nil means that they may be.
    public static func refuses(_ text: String) -> String? {
        let words = text.trimmingCharacters(in: .whitespacesAndNewlines)
        // A key alone, such as 1 or y, is how its questions are answered.
        if words.count < 2 { return words.isEmpty ? "there is nothing to write" : "one letter alone could answer a question of Claude, so I do not write it" }
        if text.count > 4000 { return "that is too long for the owner to check" }
        if text.contains(where: \.isNewline) { return "to Claude I write one line without line breaks, because Return can answer a question or send" }
        if text.unicodeScalars.contains(where: { $0.properties.generalCategory == .control || $0.properties.generalCategory == .format }) { return "there is something invisible in that text" }
        if let first = words.first, "/!#@&".contains(first) { return "a message that begins with \(first) is a command there, so I do not write it" }
        if case .deny(let why) = Safety.check(.type(nil, text), target: nil, focus: nil, bundle: "claude") { return why }
        return nil
    }
    /// Words that agree to something, or that ask for something risky. Somebody else could want them said for the owner, so a bare "yes" is not enough then.
    public static func agrees(_ text: String) -> Bool {
        Safety.heavy(text) || Safety.hit(#"(?i)\b(?:yes|yeah|yep|yup|ok(?:ay)?|sure|go (?:on|ahead|for it)|proceed|continue|carry on|approved?|allow(?:ed)?|accept(?:ed)?|confirm(?:ed)?|agreed?|granted?|do (?:it|that|this|so)|haan?|ja|oui|si|tak|ano)\b"#, text)
    }
}
