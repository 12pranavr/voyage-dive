import Foundation

public enum Verdict: Equatable, Sendable {
    case allow, confirm(String), deny(String)
    /// The "Never ask" mode runs what would have been asked. It never unlocks a refusal.
    public func inMode(asks: Bool) -> Verdict {
        if !asks, case .confirm = self { return .allow }
        return self
    }
}

/// Every step from every lane passes here right before it runs.
/// Rules follow Freefall's gate.py (MIT), with label checks added.
public enum Safety {
    /// Only what reaches other people, costs money, gives something away or cannot be taken back.
    /// Opening, closing, moving, showing and writing never ask: one question before it posts, sends, deletes or pays is what the owner wants, and no others.
    private static let risky = #"(?i)\b(send|reply all|delete|remove|erase|discard|don['’]?t save|pay|buy|purchase|checkout|check out|subscribe|unsubscribe|transfer|withdraw|donate|submit|publish|go live|confirm|approve|accept|agree|authorize|allow|install|uninstall|sign out|log out|shut down|restart|deploy|overwrite|sell|bid|bet|deposit|book now|reserve|sign in|log in|continue with|force quit|quit anyway|without saving|(?:leave|exit) (?:the |this )?(?:group|community|channel|server|team|workspace|organi[sz]ation)|empty (?:the )?(?:recycle )?(?:bin|trash|junk|spam)|(?:move|send|put|throw)\b.{0,40}\b(?:bin|trash)|(?:place|create|confirm|complete)(?: an?| your| the| my)? (?:order|booking|purchase|reservation)|order now|cancel(?: my| the| your| this)? (?:order|subscription|booking|plan|membership|reservation|trip|ticket)|(?:close|deactivate)(?: my| the| your| this)? account|factory reset|reset (?:all|everything|passwords?|settings|your|this|to)|format (?:the |this )?(?:disk|drive|volume|card|stick)|share (?:now|post|story|reel)|clear\b.{0,30}?\b(?:all|everything|data|history|cache|cookies|chats?))\b"#
    /// Words that are often only a name: "Post by Anna" is something to read, "Post", "Post now" and "Save and post" publish. They count at the start, or after "and".
    private static let deeds = #"(?i)(?:^\W*(?:yes\W+)?|\b(?:and|then|schedule|boost|promote|finish)\s+(?:this |your |my |the |a )?|[&+]\s*)(?:(?:re)?(?:post|tweet)|retweet|invite|trash|grant|trade)\b(?!\s+(?:by|from|of|with|in|office|production|show|only|can|\d))"#
    /// These only as the whole name of a button, or as the last word of a menu. "Share" can publish, "Share this film with a friend" and "Share…" open a box, "Sort order" sorts.
    private static let whole = #"(?i)^(?!.*(?:…|\.\.\.))\W*(share|order|bin|leave|reset|replace|swap|convert|merge|merge pull request|schedule|schedule (?:send|post|message))\W*$"#
    /// Buttons that mostly open something to write in: "Create post", "New invite". Where words already stand in a box, the same button can be the last step.
    private static let opens = #"(?i)^\s*(create|new|add)\b.*\b(post|tweet|invite|invitation)\W*$"#
    private static let shell = #"(?i)(rm\s+-[a-z]*r[a-z]*f|rm\s+-[a-z]*f[a-z]*r|\bsudo\b|\bmkfs\b|\bdd\s+if=|:\(\)\s*\{|curl[^|]*\|\s*(ba|z)?sh|wget[^|]*\|\s*(ba|z)?sh|\bdiskutil\s+erase|csrutil\s+disable)"#
    private static let runs = #"(?i)\b(run|execute|debug|paste|play|start|launch|continue|yes|proceed|ok|okay|apply|always|commit|push)\b"#
    /// A long link on a web page is mostly a title, such as "How to install Unreal". It asks when it starts with what it does: "Delete my account and everything in it".
    private static let firm = #"(?i)(?:^\W*(?:(?:yes|please|permanently|i|click(?: here)? to|tap to|press to)\W+)*(?:pay|buy|delete|remove|unsubscribe|transfer|withdraw|donate|confirm|approve|accept|agree|authorize|allow|grant|install|uninstall|sign out|log out|sign in|log in|continue with|send|submit|publish)\b|\b(?:clear\b.{0,30}?\b(?:data|history|cookies)|place (?:your |the )?order|buy now|(?:delete|close|deactivate) (?:my|your|this) account)\b)"#
    /// Fields for codes, cards and numbers that identify a person.
    private static let codes = #"(?i)\b(cvv|cvc|cvn|card (?:number|no)|(?:credit|debit) card|security code|one[- ]time (?:password|code|pin)|otp|verification code|authentication code|two[- ]factor|2fa|(?:upi|atm|card|m)[- ]?pin|passcode|passphrase|recovery (?:code|phrase|key)|seed phrase|social security|aadhaar|aadhar|iban|account number)\b"#
    /// 13 to 19 digits with the check digit of a payment card, also when spaces or hyphens stand between them.
    static func holdsCard(_ text: String) -> Bool {
        guard let all = try? NSRegularExpression(pattern: #"(?<!\d)\d(?:[ -]?\d){12,18}(?!\d)"#) else { return true }
        return all.matches(in: text, range: NSRange(text.startIndex..., in: text)).contains { m in
            let digits = text[Range(m.range, in: text)!].compactMap(\.wholeNumberValue)
            return digits.reversed().enumerated().reduce(0) { $0 + ($1.offset % 2 == 0 ? $1.element : $1.element * 2 > 9 ? $1.element * 2 - 9 : $1.element * 2) } % 10 == 0
        }
    }
    /// Keys that only move around or open something, whatever page is open.
    public static func harmless(_ keys: [String], bundle: String) -> Bool {
        let combo = (Keys.modifiers.filter(keys.contains) + keys.filter { !Keys.modifiers.contains($0) }).joined(separator: "+")
        return safeCombos.contains(combo) && !(combo == "cmd+r" && runsCode(bundle)) || keys.allSatisfy(safeKeys.contains)
    }
    /// Keys that close, hide or change tabs and windows, whatever page is open.
    public static func leaves(_ keys: [String]) -> Bool {
        let combo = (Keys.modifiers.filter(keys.contains) + keys.filter { !Keys.modifiers.contains($0) }).joined(separator: "+")
        return ["cmd+w", "cmd+q", "cmd+h", "cmd+m", "cmd+shift+t", "cmd+shift+n", "cmd+shift+[", "cmd+shift+]", "cmd+ctrl+f", "ctrl+left", "ctrl+right", "ctrl+up", "ctrl+down"].contains(combo) || (keys.count == 2 && keys[0] == "cmd" && keys[1].count == 1 && "123456789".contains(keys[1]))
    }
    /// Menu commands that put something into the page or field with the cursor.
    public static func fills(_ path: String) -> Bool { hit(#"(?i)\b(paste|auto ?fill|insert|cut|delete|dictation)\b"#, path) }
    /// Buttons that open a box on one page and publish what is in it on the next.
    public static func posts(_ target: Target) -> Bool { hit(#"(?i)^\s*(reply|comment|add (?:a )?comment|save changes)\b"#, target.label) }
    /// Apps where typed or pasted text can run as code. Matched broadly: a wrong match only costs a question.
    private static let codeApps = #"(?i)(term|shell|console|iterm|warp|kitty|ghostty|alacritty|wezterm|hyper|tabby|script|automator|vscode|vscodium|todesktop|cursor|windsurf|exafunction|jetbrains|com\.apple\.dt\.|xcode|zed|sublime|nova|textmate|bbedit|emacs|vim|android\.studio|anthropic|openai|raycast|alfred|shortcuts|workflow|keyboardmaestro|hammerspoon|bettertouchtool|jupyter|rstudio|docker)"#
    /// The same in the other languages, matched on folded text (Words.fold).
    private static let riskyAbroad = Words.pattern(Words.risky)
    private static let runsAbroad = Words.pattern(Words.runs)
    private static let sendsAbroad = #"^\s*"# + Words.pattern(Words.sendButtons)
    private static let sendVerbs = Set(Words.sendVerbs.map(Words.fold)), sendNo = Set(Words.sendNo.map(Words.fold))
    private static let sendLater = Set(Words.sendLater.map(Words.fold)), sendToMe = Set(Words.sendToMe.map(Words.fold))
    private static let sendNoAfter = Set(Words.sendNoAfter.map(Words.fold))
    private static let guardedApps = #"(?i)\b(terminal|iterm|warp|kitty|ghostty|alacritty|wezterm|hyper|console|script editor|automator|shortcuts|system settings|keychain access|passwords|disk utility|migration assistant)"#

    /// Typed text reaches a shell in these apps, so every entry is shown and asked.
    public static func runsCode(_ bundle: String) -> Bool { bundle.isEmpty || hit(codeApps, bundle) }

    /// Characters that a question cannot show truthfully: line breaks, controls, invisible and text-direction marks.
    private static func hidden(_ c: Unicode.Scalar) -> Bool {
        switch c.properties.generalCategory {
        case .control, .format, .lineSeparator, .paragraphSeparator, .privateUse, .surrogate, .unassigned: true
        default: false
        }
    }
    /// A drag that can lose or send something: onto a bin, or along a "slide to pay". What stands on a card that is moved does not matter.
    public static func dropAsks(_ from: String, _ to: String, place: Readers = .other) -> Bool {
        if undone(to, place), !hit(#"(?i)\b((?:slide|swipe|drag) to|power off)\b"#, from) { return false }
        let away = #"(?i)\b(bin|trash|airdrop|delete|remove|erase)\b"#
        return hit(away, to) || hit(#"(?i)\b((?:slide|swipe|drag) to|power off|(?:to|into|onto) (?:the )?(?:bin|trash))\b"#, from)
    }
    /// What Claude calls a spot in the picture, without the words around the name: "the blue Post button at the bottom" is "Post".
    public static func bare(_ what: String) -> String {
        what.replacingOccurrences(of: #"(?i)\s+(?:at|in|on|near|next to|under|below|above|beside|inside|to)\s+(?:the|its|this|that)\b.*$"#, with: "", options: .regularExpression)
            .replacingOccurrences(of: #"(?i)\b(?:the|a|an|blue|green|red|orange|white|black|gr[ae]y|purple|big|small|little|large|round|main|button|icon|link|arrow|control|item|that says|says|called|named|labell?ed)\b"#, with: " ", options: .regularExpression)
            .split(whereSeparator: \.isWhitespace).joined(separator: " ")
    }
    /// Who reads what is written. `notes`: nobody else, and Return is a new line. `ai`: an AI that answers. `other`: it can reach people.
    public enum Readers: Sendable { case other, notes, ai }
    /// Apps for notes, documents and boards.
    public static func writes(_ bundle: String) -> Bool { hit(#"(?i)^(com\.(apple\.(Notes|TextEdit|iWork\..*|Pages|Keynote|Numbers|freeform|reminders|Stickies)|microsoft\.(Word|Excel|Powerpoint)|figma\.Desktop|milanote\..*)|notion\.id|md\.obsidian|net\.shinyfrog\.bear)$"#, bundle) }
    public static func chats(_ bundle: String) -> Bool { hit(#"(?i)(whatsapp|mobilesms|telegram|signal|slack|discord|teams|messenger|\.mail$|outlook|spark)"#, bundle) }
    /// A box for words to somebody, by its name.
    private static func talks(_ field: Target) -> Bool { hit(#"(?i)\b(messages?|comments?|reply|replies|chat|post|tweet|say|mail|status|caption|happening|mind)\b"#, field.label) }
    /// One line to look something up, not sent to anybody.
    public static func looksUp(_ field: Target) -> Bool {
        field.role == "search" || (field.role == "field" && !talks(field) && hit(#"(?i)\b(search|find|filter|address|url|website|go to|query)\b"#, field.label))
    }
    /// Apps in which nothing can be sent to anybody: files, pictures, music, film and 3D.
    private static func quiet(_ bundle: String) -> Bool {
        hit(#"(?i)^(com\.apple\.(finder|preview|photos|photobooth|music|tv|podcasts|ibooksx|quicktimeplayerx|voicememos|calculator|maps|weather|clock|stocks|dictionary|fontbook|ical|garageband.*|imovie.*|finalcut.*|logic.*|motionapp)|com\.(adobe|blackmagic-design|epicgames|spotify|colliderli|lemon|bytedance)\..*|org\.(blenderfoundation|videolan)\..*)$"#, bundle)
    }
    /// Notes and boards keep what is deleted, and command Z brings it back.
    private static func undone(_ label: String, _ place: Readers) -> Bool {
        place == .notes && hit(#"(?i)\b(delete|remove|trash|bin)\b"#, label) && !hit(#"(?i)\b(permanent(?:ly)?|forever|empty|accounts?|workspace|team|everyone|members?|users?|access)\b"#, label)
    }
    /// The few keys that ask: they send, delete, end the session or eject a disk. All others only write, move, open or mark, or can be undone.
    private static func critical(_ keys: [String], _ focus: Target?, _ bundle: String, _ place: Readers) -> Bool {
        guard let last = keys.last else { return true }
        let with = Set(keys.dropLast()), field = focus?.isField == true
        switch last {
        case "return": return !with.isDisjoint(with: ["cmd", "ctrl"]) && place == .other && !quiet(bundle)     // with shift or option it is a new line
        case "delete", "forwarddelete": return with.count > 1 || !(field || place == .notes)
        case "q": return with.contains("cmd") && with.count > 1
        case "escape": return with.count > 2
        case "e": return with == ["cmd"] && hit(#"(?i)^com\.apple\.finder$"#, bundle)
        case "d": return with == ["cmd", "shift"] && chats(bundle)
        case "1", "3": return with == ["shift"] && !field && place == .other && (chats(bundle) || Policy.isBrowser(bundle))     // in a mail page # deletes and ! reports
        case "space": return with.contains("cmd") && !with.contains("ctrl")
        default: return false
        }
    }

    /// What only a real click may confirm: money, access, running code, and what is gone for good. For everything else a spoken yes is enough.
    public static func handOnly(_ step: Step, _ label: String, bundle: String, place: Readers = .other) -> Bool {
        if runsCode(bundle) || Policy.alwaysAsks(bundle) { return true }
        switch step {
        case .type: return false
        case .key(let keys):
            let combo = (Keys.modifiers.filter(keys.contains) + keys.filter { !Keys.modifiers.contains($0) }).joined(separator: "+")
            return !["return", "cmd+return", "shift+return", "cmd+shift+return", "cmd+shift+d", "cmd+v", "cmd+delete", "delete", "forwarddelete", "space"].contains(combo) || lasting(label, bundle, place)
        default: return lasting(label, bundle, place)
        }
    }
    /// The same for a drag: onto a bin it can be taken back, along a "slide to pay" not.
    public static func handOnly(from: String, to: String, bundle: String, place: Readers = .other) -> Bool {
        runsCode(bundle) || Policy.alwaysAsks(bundle) || hit(#"(?i)\b((?:slide|swipe|drag) to|power off|erase|format)\b"#, from + " " + to) || (!hit(#"(?i)\b(bin|trash|airdrop)\b"#, from + " " + to) && lasting(to, bundle, place))
    }
    /// Money, access, and everything that nobody can take back. Finder, Mail, Photos, notes and boards keep for a while what is deleted.
    private static func lasting(_ label: String, _ bundle: String, _ place: Readers) -> Bool {
        if sends(Target(role: "button", label: label)) { return false }
        if hit(#"(?i)\b(pay|buy|purchase|check ?out|orders?|subscribe|transfer|withdraw|donate|deposit|sell|trade|bid|bet|swap|convert|book|booking|reserve|reservation|confirm|sign in|log in|sign out|log out|continue with|authorize|allow|grant|approve|accept|agree|install|uninstall|deploy|merge|accounts?|subscription|membership)\b"#, label) { return true }
        if hit(#"(?i)\b(discard|don['’]?t save|without saving|erase|format|reset|overwrite|replace|shut down|restart|force quit|quit anyway|permanent(?:ly)?|forever|for everyone|empty|clear)\b"#, label) { return true }
        if hit(#"(?i)\b(delete|remove)\b"#, label) { return !(place == .notes || writes(bundle) || hit(#"(?i)^com\.apple\.(finder|mail|photos)$"#, bundle)) }
        return hitFolded(riskyAbroad, label)
    }
    /// The buttons of a box that asks whether to save, when one of them throws the work away.
    public static func losesWork(_ buttons: [String]) -> Bool {
        let k = buttons.map(Router.key)
        return k.contains("cancel") && k.contains { $0 == "save" || $0.hasPrefix("save ") } && k.contains { ["don t save", "delete", "discard", "discard changes", "revert changes"].contains($0) }
    }
    /// A tool that makes a box to write in. Right after a click on it the keys go there, also in apps that do not tell macOS so.
    public static func opensText(_ label: String) -> Bool { hit(#"(?i)^\W*(?:(?:insert|add|new|create)\s+)?(?:an?\s+)?(?:text(?:\s*(?:box|tool|field))?|(?:sticky\s+)?note|sticky|label|title|heading)\W*$"#, label) }

    /// "Start video call with Rohan 101" names who a chat is with.
    public static func partner(_ label: String) -> String? {
        guard let r = label.range(of: #"(?i)^\W*(?:start |make )?(?:a )?(?:voice|video|audio) call (?:with|to) "#, options: .regularExpression) else { return nil }
        let name = label[r.upperBound...].trimmingCharacters(in: .whitespacesAndNewlines)
        return name.isEmpty ? nil : name
    }
    /// The question in plain words, saying what goes where: "Send it to Rohan?", "Post it on linkedin.com?".
    public static func plainly(_ label: String, place: String, who: String? = nil) -> String {
        let k = Router.key(label)
        let reach = ["send": "Send it", "send now": "Send it", "send message": "Send the message", "send email": "Send the email", "reply": "Send the reply", "send reply": "Send the reply"][k]
        let short = ["post": "Post it", "post now": "Post it", "tweet": "Post it", "share": "Share it", "publish": "Publish it", "submit": "Submit it", "schedule": "Schedule it", "comment": "Post the comment",
                     "delete": "Delete it", "remove": "Remove it", "discard": "Throw it away", "don t save": "Close it without saving"][k]
        if let reach { return "\(reach) \(who.map { "to \(plain($0))" } ?? place)?" }
        return "\(short ?? "Click “\(plain(label))”") \(place)?"
    }

    /// A name for a question: short, on one line, with nothing invisible in it.
    public static func plain(_ text: String) -> String { String(shown(text).prefix(60)) }
    private static func shown(_ text: String) -> String {
        // WhatsApp puts a mark for left-to-right writing before every name. It changes nothing in what is shown here, so it is left out.
        String(String.UnicodeScalarView(text.unicodeScalars.filter { ![0x200E, 0x200F, 0x061C].contains($0.value) }.map { hidden($0) ? "·" : $0 }))
    }

    /// `app` and `bundle` describe what was found on disk; `bundle` is nil for a folder.
    /// `alias` is set only for an exact match in the fixed name table, never for a guess from part of a name.
    public static func checkOpen(app: String, bundle: String?, alias: String?, request: String) -> Verdict {
        let label = shown(app)
        if hit(guardedApps, app) || bundle.map(runsCode) == true { return .confirm("Open \(label)?") }
        let said = " " + Router.key(request) + " "
        let named = [app, alias ?? ""].map(Router.key).contains { !$0.isEmpty && said.contains(" " + $0 + " ") }
        return named ? .allow : .confirm("Open \(label)? You did not name it.")
    }

    /// Going to an open window. Words that point at one window count as naming it, since the AI works out which one that is.
    public static func checkWindow(app: String, bundle: String, request: String) -> Verdict {
        checkOpen(app: app, bundle: bundle, alias: nil, request: Place.pointed(request) ? app : request)
    }

    /// Text on a screen must not be able to pick an address. The owner said it exactly, or asked to go to its name: "open example" for example.com.
    /// Other words never count, and only .com is guessed. `nil` means not said, `false` means only the name was said.
    public static func saidAddress(_ site: String, _ request: String) -> Bool? {
        func bare(_ w: String) -> String { w.hasPrefix("www.") ? String(w.dropFirst(4)) : w }
        let site = bare(site.lowercased()), edge = CharacterSet(charactersIn: ".,!?;:\"'()“”‘’")
        let words = request.lowercased().replacingOccurrences(of: " dot ", with: ".").components(separatedBy: .whitespacesAndNewlines)
            .map { bare($0.trimmingCharacters(in: edge)) }.filter { !$0.isEmpty }
        if words.contains(site) { return true }
        let parts = site.split(separator: ".").map(String.init)
        guard parts.count == 2, parts[1] == "com" else { return nil }
        for start in words.indices.dropFirst() where ["open", "visit", "to", "launch"].contains(words[start - 1]) {
            var joined = ""
            for w in words[start...].prefix(4) { joined += w; if joined == parts[0] { return false } }
        }
        return nil
    }

    /// Without questions, code apps get keys only when the owner's words or the app in front at the start point there.
    public static func meantCode(app: String, bundle: String, start: String?, request: String) -> Bool {
        if bundle == start { return true }
        let said = Set(Router.key(request).split(separator: " "))
        return !said.isDisjoint(with: ["terminal", "shell", "command", "code", "script"]) || Router.key(app).split(separator: " ").contains { $0.count > 2 && said.contains($0) }
    }

    /// A web address can carry text off this Mac, so words the owner did not say are shown first.
    public static func checkWeb(_ site: String, _ query: String, request: String) -> Verdict {
        let said = Set(Router.key(request.lowercased().replacingOccurrences(of: " dot ", with: ".")).split(separator: " "))
        let named: Bool
        if site.contains(".") {
            guard let exact = saidAddress(site, request) else { return .deny("I only open addresses you say.") }
            named = exact
        } else {
            named = said.contains(Substring(site)) || (site == "google" && !query.isEmpty) || (site == "x" && said.contains("twitter"))
        }
        let spoken = Router.key(query).split(separator: " ").allSatisfy(said.contains)
        if named, spoken { return .allow }
        return .confirm(query.isEmpty ? "Open \(site)?" : "Search \(site) for “\(shown(query))”?")
    }

    private static let safeCombos: Set<String> = ["cmd+l", "cmd+t", "cmd+f", "cmd+c", "cmd+a", "cmd+z", "cmd+shift+z", "cmd+s", "cmd+n", "cmd+r", "cmd+[", "cmd+]", "cmd+=", "cmd+-", "ctrl+tab", "ctrl+shift+tab", "shift+tab", "cmd+tab"]
    private static let safeKeys: Set<String> = ["up", "down", "left", "right", "tab", "escape", "pageup", "pagedown", "home", "end"]

    private static func hit(_ pattern: String, _ text: String) -> Bool { text.range(of: pattern, options: .regularExpression) != nil }
    /// For the Words patterns: no case, no accents, one kind of apostrophe.
    private static func hitFolded(_ pattern: String, _ text: String) -> Bool { hit(pattern, Words.fold(text).replacingOccurrences(of: "’", with: "'")) }
    /// A label that asks first in any language.
    static func risky(_ label: String) -> Bool {
        let end = label.components(separatedBy: " > ").last ?? label
        return hit(risky, label) || hit(deeds, end) || hit(whole, end) || hitFolded(riskyAbroad, label)
    }
    /// A label that runs or pastes something in a code app, in any language.
    static func runs(_ label: String) -> Bool { hit(runs, label) || hitFolded(runsAbroad, label) }

    /// A click that sends a message or mail.
    public static func sends(_ target: Target) -> Bool { hit(#"(?i)^\s*send\b"#, target.label) || hitFolded(sendsAbroad, target.label) }

    /// The owner's own words ask to send: "send", "reply", "forward", or a request that starts with "text", "message" or "tell".
    /// "Write an email to Bob saying hi" does not: that ends at the filled draft. A send verb with "don't", "not", "never" or "no"
    /// up to four words before it, or "yet", "later", "tomorrow", "when" or "after" up to three words after it, does not count,
    /// and neither does "send me a summary", which asks for something to come to the owner.
    public static func askedToSend(_ words: String) -> Bool {
        let w = Router.key(Router.clean(words)).split(separator: " ").map { Words.fold(String($0)) }
        if let first = w.first, ["text", "message", "dm", "tell", "imessage", "whatsapp"].contains(first) { return true }
        let verbs = sendVerbs, no = sendNo, wait = sendLater
        for (i, word) in w.enumerated() where verbs.contains(word) {
            // "can" only counts as a no in "can't", which splits into "can t".
            // "No" counts only right before the verb and not as the first word: "no, send it" is a correction that wants it sent.
            // Spanish and Italian put it first: "no envíes", "no inviare".
            let noFirst = i >= 1 && w[i - 1] == "no" && (i >= 2 || !["send", "reply", "respond", "forward"].contains(word))
            let before = w[max(0, i - 4)..<i].enumerated().contains { j, b in no.contains(b) && (b != "can" || w[max(0, i - 4) + j + 1] == "t") } || noFirst
            let after = w[(i + 1)..<min(w.count, i + 4)]
            // "Write a reply" names a thing, not the act of sending.
            let noun = i > 0 && ["a", "an", "the", "my", "your", "this", "that", "his", "her", "their"].contains(w[i - 1])
            if before || noun || after.contains(where: wait.contains) || after.contains(where: sendNoAfter.contains) { continue }
            if let next = w[(i + 1)...].first, sendToMe.contains(next) { continue }
            return true
        }
        return false
    }

    /// In Never ask mode a Send the owner did not ask for still asks, with who and what it goes to.
    public static func keepsQuestion(_ step: Step, target: Target?, focus: Target?, words: [String]) -> Bool {
        let sending: Bool = switch step {
        case .click: target.map(sends) ?? false
        case .key(let keys): keys == ["return"] && focus.map(body) == true
        default: false
        }
        return sending && !words.contains(where: askedToSend)
    }

    /// A field that can hold a message, not its address line, subject or a search. Return there can send it.
    public static func body(_ field: Target) -> Bool {
        let k = Router.key(field.label)
        return field.isField && field.role != "search" && !["to", "cc", "bcc", "from", "subject"].contains { k == $0 || k.hasPrefix($0 + " ") }
    }

    /// A field whose words a "Reply" or "Comment" button would publish. Search boxes keep their words when it is pressed.
    public static func box(_ field: Target) -> Bool { body(field) && !Router.key(field.label).hasPrefix("search") }

    /// Who a message goes to and how it starts, from the fields of the window, so a yes is never blind.
    /// `fields` are field targets with what they hold. Nil when neither can be read.
    public static func sendDetail(_ fields: [(Target, String)]) -> String? {
        func plain(_ s: String, _ n: Int) -> String {
            let one = shown(s.components(separatedBy: .newlines).joined(separator: " ")).trimmingCharacters(in: .whitespaces)
            return one.count > n ? String(one.prefix(n)) + "…" : one
        }
        let to = fields.first { Router.key($0.0.label).hasPrefix("to") && !$0.1.trimmingCharacters(in: .whitespaces).isEmpty }.map { plain($0.1, 60) }
        let text = fields.filter { body($0.0) }.map(\.1).filter { !$0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }.max { $0.count < $1.count }.map { plain($0, 60) }
        switch (to, text) {
        case let (t?, b?): return "To \(t): “\(b)”"
        case let (t?, nil): return "To \(t)"
        case let (nil, b?): return "“\(b)”"
        default: return nil
        }
    }

    /// A question about sending also shows who gets it and what it says.
    public static func detailed(_ verdict: Verdict, _ detail: String?) -> Verdict {
        guard let detail, case .confirm(let ask) = verdict else { return verdict }
        return .confirm(ask + " " + detail)
    }

    /// `focus` is the field that has the keyboard, when known.
    /// `drafting` says that words may stand in a box of the window. Then a button without a name could send them, and so could Return. `place` says who would read them.
    public static func check(_ step: Step, target: Target?, focus: Target?, bundle: String, drafting: Bool = true, place: Readers = .other) -> Verdict {
        let waiting = drafting && place == .other
        switch step {
        case .click:
            guard let target else { return .deny("That control is gone.") }
            if target.label.isEmpty { return waiting || runsCode(bundle) || chats(bundle) ? .confirm("Click a \(target.role) with no name?") : .allow }
            // The question goes to an AI, not to a person.
            if place == .ai, hit(#"(?i)^\s*(send|submit|ask)(?: (?:message|prompt|question))?\W*$"#, target.label) { return .allow }
            // The Bin in a sidebar only shows what is in it. A button of that name throws something away.
            if ["trash", "bin"].contains(Router.key(target.label)), target.role != "button" { return .allow }
            if undone(target.label, place) { return .allow }
            let title = target.role == "link" && Policy.isBrowser(bundle) && target.label.split(separator: " ").count > 4
            let ask = (title ? hit(firm, target.label) || hitFolded(sendsAbroad, target.label) : risky(target.label) || (waiting && hit(opens, target.label))) || (runsCode(bundle) && runs(target.label)) || (chats(bundle) && hit(#"(?i)^\s*forward\W*$"#, target.label))
            return ask ? .confirm("Click “\(shown(String(target.label.prefix(60))))”?") : .allow
        case .point(_, _, let name):
            // The AI chose the name from a picture, so what macOS knows about that place counts as well.
            let names = [name, target?.label ?? ""]
            if names.contains(where: { risky($0) || (runsCode(bundle) && runs($0)) }) { return .confirm("Click “\(shown(String(name.prefix(60))))”?") }
            // A real name that shares no word with the AI's name belongs to something around the place.
            let words = Set(Router.key(name).split(separator: " "))
            if words.isDisjoint(with: Router.key(target?.label ?? "").split(separator: " ")) { return .confirm("Click “\(shown(String(name.prefix(60))))”? Only the AI can name it, from the picture.") }
            return .allow
        case .type(_, let text):
            if (target ?? focus)?.role == "password" { return .deny("I never type into password fields.") }
            if [target, focus].contains(where: { $0.map { hit(codes, $0.label) } ?? false }) { return .deny("I never type codes or card details.") }
            if holdsCard(text) { return .deny("I never type card numbers.") }
            let plain = text.replacingOccurrences(of: #"\$\{?IFS\}?"#, with: " ", options: .regularExpression)
                .replacingOccurrences(of: #"[\\'"`]"#, with: "", options: .regularExpression)
            if hit(shell, plain) { return .deny("That text is a dangerous shell command.") }
            if runsCode(bundle) {
                if text.count > 300 { return .deny("That is too much text to check for this app.") }
                if text.unicodeScalars.contains(where: hidden) { return .deny("I only type one plain line at a time in this app.") }
                return .confirm("Type this here? \(text)")
            }
            if text.contains(where: \.isNewline), place == .other, !quiet(bundle) { return .confirm("Type several lines? Line breaks can send a message.") }
            return .allow
        case .key(let keys):
            // Cmd+R runs the program in code apps.
            if harmless(keys, bundle: bundle) { return .allow }
            let combo = (Keys.modifiers.filter(keys.contains) + keys.filter { !Keys.modifiers.contains($0) }).joined(separator: "+")
            if runsCode(bundle) { return .confirm(combo == "cmd+v" ? "Paste here? It can run or send something." : combo == "return" ? "Press Return? It can send or submit." : "Press \(combo)?") }
            if combo == "return" {
                guard let focus else { return place == .notes || quiet(bundle) ? .allow : .confirm("Press Return? It can send or submit.") }
                if focus.isField {
                    // Looking something up, a new line in a note, a new name for a file, or a question to an AI.
                    if looksUp(focus) || place == .ai || (place == .notes && !talks(focus)) || quiet(bundle) { return .allow }
                    if !drafting, !talks(focus), !chats(bundle) { return .allow }
                } else if !focus.label.isEmpty, !risky(focus.label), !chats(bundle), !waiting { return .allow }     // it presses what has the keyboard
                return .confirm("Press Return? It can send or submit.")
            }
            // Space on a button presses it.
            if combo == "space", let focus, !focus.isField { return risky(focus.label) || (focus.role == "button" && focus.label.isEmpty && waiting) ? .confirm("Press space?") : .allow }
            return critical(keys, focus, bundle, place) ? .confirm("Press \(combo)?") : .allow
        case .open(let name): return checkOpen(app: name, bundle: "", alias: nil, request: "")
        case .web(let site, let query): return checkWeb(site, query, request: "")
        case .scroll, .glide, .notifications, .back, .take, .look, .read, .see, .windows, .window, .note, .hard, .say, .done: return .allow
        }
    }
}
