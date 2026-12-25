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
    private static let risky = #"(?i)\b(send|reply all|delete|remove|erase|discard|don['’]?t save|pay|buy|purchase|checkout|check out(?! (?:the|this|our|my|these|his|her|their|what|how|more|new)\b)|subscribe|unsubscribe|transfer|withdraw|donate|submit|publish|go live|confirm|approve|accept|agree|authorize|allow|install|uninstall|(?:sign|log)[- ]?(?:in|out|off)|log[- ]?on|shut down|restart|deploy|overwrite|sell|bid|bet|deposit|book now|reserve|continue with|force quit|quit anyway|without saving|(?:leave|exit) (?:the |this )?(?:group|community|channel|server|team|workspace|organi[sz]ation|conversation|chat)|empty (?:the |your )?(?:recycle )?(?:bin|trash|junk|spam|folder|deleted (?:items|messages))|purge|(?:move|send|put|throw)\b.{0,40}\b(?:bin|trash)|(?:place|create|confirm|complete)(?: an?| your| the| my)? (?:order|booking|purchase|reservation)|order now|cancel(?: my| the| your| this)? (?:order|subscription|booking|plan|membership|reservation|trip|ticket)|(?:close|deactivate)(?: my| the| your| this)? account|factory reset|reset (?:all|everything|passwords?|settings|your|this|to)|format (?:the |this )?(?:disk|drive|volume|card|stick)|share (?:now|post|story|reel)|clear\b.{0,30}?\b(?:all|everything|data|history|cache|cookies|chats?))\b"#
    /// Words that are often only a name: "Post by Anna" is something to read, "Post", "Post now" and "Save and post" publish. They count at the start, or after "and".
    private static let deeds = #"(?i)(?:^\W*(?:yes\W+)?|\b(?:and|then|schedule|boost|promote|finish)\s+(?:this |your |my |the |a )?|[&+]\s*)(?:(?:re)?(?:post|tweet)|retweet|invite|trash|grant|trade)\b(?!\s+(?:by|from|of|with|in|office|production|show|only|can|\d))"#
    /// These only as the whole name of a button, or as the last word of a menu. "Share" can publish, "Share this film with a friend" and "Share…" open a box, "Sort order" sorts.
    /// Three of them go on with what they do it to: a branch, a file, a whole device. "Merge Layers", "Replace All" and "Reset Zoom" are none of these.
    private static let whole = #"(?i)^(?!.*(?:…|\.\.\.))\W*(share|order|bin|empty|leave|reset|replace|swap|convert|merge|schedule|schedule (?:send|post|message)|merge (?:(?:the|this|an?|current|selected) )*(?:pull request|branch(?:es)?)\b.*|merge (?:.{1,40} )?into (?:main|master|trunk|develop|production|release)|(?:squash|rebase) (?:and|&) merge|replace (?:(?:the|this|these|existing|old|original|current|selected) )*(?:files?|folders?|items?|documents?|existing|original|it)(?: (?:in|at|on) .{1,40})?|reset (?:(?:the|this|my|your) )*(?:iphone|ipad|ipod|mac(?:book)?(?: (?:pro|air|mini|studio))?|(?:apple )?watch|phone|tablet|device|computer|pc|tv|router|network settings))\W*$"#
    /// Buttons that mostly open something to write in: "Create post", "New invite". Where words already stand in a box, the same button can be the last step.
    private static let opens = #"(?i)^\s*(create|new|add)\b.*\b(post|tweet|invite|invitation)\W*$"#
    /// Money, access and new programs, in the words of shops, stores, share boxes and browsers.
    private static let costs = #"(?i)(?:\b(?:authori[sz]e|authenticate|sign[- ]?up|continue as|create (?:an? |your |my |new )*account|recharge|top[- ]?up|renew|invest|redeem|start (?:my |your |an? |the )?(?:free )?trial|try (?:.{1,30} )?(?:for )?free|upgrade (?:now|plan|to)|request (?:an? )?(?:money|payment|(?:edit )?access)|(?:make|proceed to|continue to|complete) (?:an? |the |my |your )?payment|add (?:money|funds|cash|credits?|balance)|book (?:tickets?|seats?|an? |your |this )|give .{0,24}\baccess|invite with (?:an? )?link|anyone (?:with|who has|on) the|(?:enable|turn on|activate) .{0,20}(?:extension|add-?on|plug-?in|macros?)|enable (?:content|macros?)|pre[- ]?order|rent (?:now|hd|uhd|4k|sd|it|this|from|for|₹|rs|\$|€|£)|connect (?:your |my |a )?wallet|(?:change|update|save|set|create|remove) (?:(?:my|your|a|the|new) )*(?:pass ?(?:word|code|key|phrase)s?|(?-i:PIN))(?!.*(?:…|\.\.\.))|(?:turn off|switch off|disable) .{0,30}\b(?:encryption|two[- ]factor|2[- ]?(?:fa|step)|verification|safe browsing|firewall|filevault|find my)|add (?:to (?:chrome|brave|edge|firefox|safari|opera|vivaldi|arc|comet)|extension|add-?on))\b|^\W*(?:book|rent|register(?: now)?|upgrade|enroll?|go (?:pro|premium)|get premium|trust(?: this .{1,20}| and .{1,20})?)\W*$)"#
    /// What everybody can see from then on.
    private static let airs = #"(?i)(?:\bstart (?:an? |the |your )?(?:live |live ?stream|stream|broadcast)|\b(?:make|set to|change to|switch to) (?:it |this )?(?:.{1,20} )?public\b|\bupload (?:directly |straight )?to\b|\bshare to (?:your |my |the )?(?:story|feed|timeline|page|profile|group|reels?)\b|\bshare (?:my|your) (?:(?:current|live) )?(?:location|screen|name|contact|number)\b|\bshare (?:current|live) location\b|\bshare (?:(?:the|this|an?|entire|whole|full|my|your) )*(?:screen|desktop)\b|\bshare (?:indefinitely|for (?:one|an?|\d+) (?:hour|minute|day)s?|until (?:the )?end of (?:the )?day)\b|^\W*(?:public|broadcast(?: (?:message|voice|now|to all)\b.*)?)\W*$)"#
    /// What a store writes on a button that installs, and sometimes takes money for it.
    private static let priced = #"(?i)^\W*(?:(?:₹|rs\.?|inr|us\$|\$|€|£|¥)\s?\d[\d,.]*(?:\s*(?:/|per|an?)\s*\w+)?|\d[\d,.]*\s?(?:₹|€|£|\$))\W*$"#
    /// Buttons that only agree to what the box around them says.
    private static let agrees = #"(?i)^\W*(?:ok(?:ay)?|yes\b.*|yep|sure|continue\b.*|proceed\b.*|go(?: ahead)?|done|finish|apply|next|i understand\b.*|understood|i(?: a|['’])m sure|turn on|enable|start|run)\W*$"#
    /// What a box says before something is gone, paid, sent or let in.
    private static let grave = #"(?i)\b(?:delet(?:e|es|ed|ing)|remov(?:e|es|ing)|eras(?:e|es|ed|ing)|empty(?:ing)? (?:the |your )?(?:bin|trash)|permanent(?:ly)?|forever|(?:can ?not|can['’]?t|no) (?:be )?(?:undone|undo|recover(?:ed)?|restored?|reverted?)|lose (?:your|all|any|unsaved|these|this|the)|(?:will|may) be lost|discard(?:ed)?|overwrit(?:e|es|ten)|already exists|format (?:the |this |your )?(?:disk|drive|volume|card|stick)|formatted|reset (?:all|everything|your|the|this|to)|pay|payments?|charged?|purchas(?:e|es|ing)|buy|subscri(?:be|ption)|(?:place|your|the|this) order|order (?:total|summary)|transfer(?:red)? (?:to|money|funds|ownership|of|your|the|this)|sen[dt]|publish(?:ed)?|(?:be|to|your|this|will) post(?:ed)?|post (?:it|this|to)|go live|(?:un)?install(?:ed|ing)?|sign(?:ed)?[- ]?(?:in|out)|log(?:ged)?[- ]?(?:in|out)|shut down|restart (?:now|your|the|this)|leave (?:the |this )?(?:group|channel|server|site|page|community|team)|access to|permissions?|allow .{1,60}\bto|going(?=\?)|rsvp)\b"#
    /// Buttons that close a box which only tells something, such as "The file was deleted".
    private static let closes = #"(?i)^\W*(?:ok(?:ay)?|done|finish|got it|close|understood)\W*$"#
    static let shell = #"(?i)(rm\s+-[a-z]*r[a-z]*f|rm\s+-[a-z]*f[a-z]*r|\bsudo\b|\bmkfs\b|\bdd\s+if=|:\(\)\s*\{|curl[^|]*\|\s*(ba|z)?sh|wget[^|]*\|\s*(ba|z)?sh|\bdiskutil\s+erase|csrutil\s+disable)"#
    private static let runs = #"(?i)\b(run|execute|debug|paste|play|start|launch|continue|yes|proceed|ok|okay|apply|always|commit|push)\b"#
    /// A long link on a web page is mostly a title, such as "How to install Unreal". It asks when it starts with what it does: "Delete my account and everything in it".
    private static let firm = #"(?i)(?:^\W*(?:(?:yes|please|permanently|i|click(?: here)? to|tap to|press to)\W+)*(?:pay|buy|delete|remove|unsubscribe|transfer|withdraw|donate|confirm|approve|accept|agree|authorize|allow|grant|install|uninstall|(?:sign|log)[- ]?(?:in|out)|continue with|send|submit|publish)\b|\b(?:clear\b.{0,30}?\b(?:data|history|cookies)|place (?:your |the )?order|buy now|(?:delete|close|deactivate) (?:my|your|this) account)\b)"#
    /// The same words further on in a title that is no link: "Save the card and pay", "Book now".
    private static let joined = #"(?i)\b(?:(?:and|&|then)\s+(?:pay|buy|send|post|publish|submit|delete|order|book|install|subscribe|confirm|accept|agree|transfer|donate|(?:sign|log)[- ]?in)|(?:pay|buy|book|order|send|post|publish|submit|subscribe|donate|install|join) now)\b|\bpay\s*(?:₹|rs\b|inr\b|\$|€|£)"#
    /// A title that asks something: "How to install Unreal".
    private static let asked = #"(?i)^\W*(?:how|why|what|when|where|who|which)\b"#
    /// When something was written. A line of a list of chats or mails has it: who, what and when.
    private static let dated = #"(?i)\b(?:(?:[01]?\d|2[0-3]):[0-5]\d|yesterday|today|(?:mon|tues|wednes|thurs|fri|satur|sun)day|(?:jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)[a-z]*\.? \d{1,2}|\d{1,2} (?:jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)[a-z]*|\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4})\b"#
    /// How much the words on something say about a click on it. On a button every word counts, and on everything nobody can place.
    /// `title`, `line`: something to read or a chat to open counts by how it starts. `name`: a clip or a note is only chosen, whatever somebody called it. `none`: a file, and what is mild.
    private enum Weight { case all, title, line, name, none }
    private static func weight(_ t: Target, _ bundle: String, _ place: Readers, _ said: String = "") -> Weight {
        let words = t.label.split(separator: " ").count, thing = ["row", "icon", "text"].contains(t.role), web = Policy.isBrowser(bundle)
        if runsCode(bundle) { return .all }
        if mild(t, bundle, place, said) { return .none }
        if thing, hit(#"(?i)^com\.apple\.finder$"#, bundle) { return .none }
        if thing, edits(bundle) || place == .notes || hit(#"(?i)^com\.apple\.(preview|photos|ical|quicktimeplayerx|voicememos)$"#, bundle) { return .name }
        if words > 3, (chats(bundle) && (thing || t.role == "button")) || (web && t.role == "row"), hit(dated, t.label) { return .line }
        // "Merge pull request #12" on a link is the title of something that was done long ago.
        if web, thing || t.role == "link" || t.role == "tab", words > 4 || hit(asked, t.label) || (t.role == "link" && hit(#"(?i)^\W*merge (?:pull request|branch)\W+\w"#, t.label)) { return .title }
        return .all
    }
    /// The word of a deed in a name that takes something back, refuses it or only arranges the owner's own things: "Undo Send", "Don't Allow", "Send to Back", "Remove from Favorites".
    /// Something else behind an "and" counts as always, and "Don't Save" throws work away.
    private static func mild(_ t: Target, _ bundle: String, _ place: Readers, _ said: String) -> Bool {
        let label = t.label, end = label.components(separatedBy: " > ").last ?? label, own = edits(bundle) || writes(bundle)
        // Changes that somebody proposed in a document. Command Z brings them back.
        if place == .notes || writes(bundle), said.isEmpty, hit(#"(?i)^\W*(?:accept|reject)(?: (?:all|the|this|selected|current|next|previous|and move to next))* (?:changes?|suggestions?|edits?|revisions?)(?: and move to next)?\W*$"#, end) { return true }
        if hit(#"(?i)\b(?:and|then|but)\b|[&+,;]"#, end) { return false }
        if hit(#"(?i)^\W*(?:undo\b(?!.*\bcheck ?out\b)|redo\b(?!.*\b(?:send|post|pay)\b)|(?:don['’]?t|do not|never|cancel(?: the| this)?) (?:allow|send(?:ing)?|shar(?:e|ing)|delet(?:e|ing|ion)|remov(?:e|ing|al)|erase|empty|(?:un)?install(?:ing|ation)?|(?:sign|log)[- ]?in|sign[- ]?up|subscribe|buy|submit|publish(?:ing)?|post(?:ing)?|trust|transfer|replace|overwrite|reset|restart|convert|merge)\b)"#, end) { return true }
        // One layer behind the other, with or without the keys for it.
        if !chats(bundle), hit(#"(?i)^\W*send (?:(?:the |this )?(?:layers?|objects?|shapes?|images?|items?|selection) )?(?:to (?:the )?(?:back|front|bottom|top)|backwards?|forwards?)(?:\W|\b(?:ctrl|control|cmd|command|shift|alt|option|opt|up|down|arrow|[a-z])\b)*$"#, end) { return true }
        // A mark or a place in a list. The thing itself stays, and one click sets it again.
        if !final(said), hit(#"(?i)^\W*(?:remove (?:.{1,40} )?from (?:(?:the|this|my|your) )*(?:side ?bar|favou?rites?|dock|toolbar|touch bar|reading list|queue|up next|playing next|continue (?:playing|watching)|watch later|playlist|album|slide ?show|recents|vips?)|(?:remove|clear) (?:(?:the|this|all|selected) )*(?:tags?|flags?|keywords?|labels?|stars?|pins?|spotlights?|highlights?|underlines?|filters?|formatting|styles?|backgrounds?|tapback|reactions?))\W*$"#, end) { return true }
        if said.isEmpty, hit(#"(?i)^\W*restart (?:(?:the|this) )?(?:game|level|round|match|race|puzzle|quiz|video|film|movie|clip|episode|song|track|slide ?show|show|presentation|animation|playback|tour|tutorial|lesson|timer|countdown)\W*$"#, end) || (Policy.isBrowser(bundle) && t.role != "menuitem" && end == label && hit(#"(?i)^\W*restart\W*$"#, end)) { return true }     // on a page it is the game, in the Apple menu the whole Mac
        // "Order" sorts in a program without a till, and "Reset" takes back what was changed on one picture.
        return said.isEmpty && ((own && hit(#"(?i)^\W*order\W*$"#, end)) || (hit(#"(?i)^com\.apple\.photos$"#, bundle) && hit(#"(?i)^\W*reset(?: (?:crop|adjustments?|edits?))?\W*$"#, end)))
    }
    /// A name somebody gave to a note or a clip: "Buy props", "Pay the crew", "Send My Love.wav", "Delete scene 4.mov". It starts with an everyday deed, and what follows is of the owner's world.
    /// "Pay now", "Buy credits", "Submit form", "Save and post" are what a program writes on a button, and whatever is not clearly a name counts as that.
    private static func given(_ label: String) -> Bool {
        guard let deed = label.range(of: #"(?i)^\W*(?:send|pay|buy|purchase|post|submit|confirm|delete|remove)\b"#, options: .regularExpression), !hit(costs, label), !hit(airs, label), !hit(#"[₹$€£]|(?i)\brs\b"#, label) else { return false }
        let rest = String(label[deed.upperBound...]), left = Router.key(rest).split(separator: " ").map(String.init).filter { !$0.allSatisfy(\.isNumber) }
        let small = Set("it this that these the a an my your our and or for to from of with in on at by me us here please again item items file files button".split(separator: " ").map(String.init))
        let program = Set("now later today tomorrow all everything everyone permanently forever anyway immediately money funds credit credits coins tokens bid trial pro premium plus plan plans subscription membership license storage google apple facebook microsoft paypal upi card cards wallet bank account accounts workspace team group member members user users guest guests editor editors people device devices access permission permissions invitation invite invites request requests feedback form application answer answers page site website changes change draft drafts reply replies review update updates app apps message messages comment comments chat chats email mail link prompt payment order booking project projects database databases preset presets library libraries timelines stills media cache render disk settings preferences history version versions template templates".split(separator: " ").map(String.init))
        return !risky(rest) && !left.allSatisfy(small.contains) && !left.contains(where: program.contains)
    }
    /// Words that belong together and mean one thing wherever they stand: "move … to the bin", "log out", "place your order".
    private static func phrase(_ label: String) -> Bool {
        var at = label.startIndex
        while let r = label.range(of: risky, options: .regularExpression, range: at..<label.endIndex) { if label[r].contains(" ") { return true }; at = r.upperBound }
        return false
    }
    /// Fields for codes, cards and numbers that identify a person.
    private static let codes = #"(?i)\b(cvv|cvc|cvn|card (?:number|no)|(?:credit|debit) card|security code|one[- ]time (?:password|code|pin)|otp|verification code|authentication code|two[- ]factor|2fa|(?:upi|atm|card|m)[- ]?pin|passcode|passphrase|recovery (?:code|phrase|key)|seed phrase|social security|aadhaar|aadhar|iban|account number)\b"#
    /// What stands in such a field is nobody's business, also when the page shows it: a password that was made visible is an ordinary field.
    public static func guarded(_ field: Target, _ text: String = "") -> Bool { field.role == "password" || hit(codes, field.label) || hit(#"(?i)\b(pass ?words?|pin|cvv|secret|api key|private key)\b"#, field.label) || holdsCard(text) }
    /// Text that a browser runs instead of looking it up, when it stands in the address bar.
    public static func runsAsCode(_ address: String) -> Bool { hit(#"(?i)^\W*(?:javascript|vbscript|data)\s*:"#, address) }
    /// Files that run or install something the moment they are opened.
    public static func launches(_ file: String) -> Bool { hit(#"(?i)\.(command|tool|terminal|jar|pkg|mpkg|mobileconfig|prefpane|workflow|action|scptd?|sh|zsh|bash)\W*$"#, file) }
    /// 13 to 19 digits with the check digit of a payment card, also when spaces or hyphens stand between them.
    static func holdsCard(_ text: String) -> Bool {
        guard let all = try? NSRegularExpression(pattern: #"(?<!\d)\d(?:[ -]?\d){12,18}(?!\d)"#) else { return true }
        return all.matches(in: text, range: NSRange(text.startIndex..., in: text)).contains { m in
            let digits = text[Range(m.range, in: text)!].compactMap(\.wholeNumberValue)
            return digits.reversed().enumerated().reduce(0) { $0 + ($1.offset % 2 == 0 ? $1.element : $1.element * 2 > 9 ? $1.element * 2 - 9 : $1.element * 2) } % 10 == 0
        }
    }
    /// The keys in one fixed order, and Return under its own name.
    private static func combo(_ keys: [String]) -> String { let k = Keys.same(keys); return (Keys.modifiers.filter(k.contains) + k.filter { !Keys.modifiers.contains($0) }).joined(separator: "+") }
    /// Keys that only move around or open something, whatever page is open.
    public static func harmless(_ keys: [String], bundle: String) -> Bool {
        let combo = combo(keys)
        return safeCombos.contains(combo) && !(combo == "cmd+r" && runsCode(bundle)) || keys.allSatisfy(safeKeys.contains)
    }
    /// Keys that close, hide or change tabs and windows, whatever page is open.
    public static func leaves(_ keys: [String]) -> Bool {
        let combo = combo(keys)
        return ["cmd+w", "cmd+q", "cmd+h", "cmd+m", "cmd+shift+t", "cmd+shift+n", "cmd+shift+[", "cmd+shift+]", "cmd+ctrl+f", "ctrl+left", "ctrl+right", "ctrl+up", "ctrl+down"].contains(combo) || (keys.count == 2 && keys[0] == "cmd" && keys[1].count == 1 && "123456789".contains(keys[1]))
    }
    /// Menu commands that put something into the page or field with the cursor.
    public static func fills(_ path: String) -> Bool { hit(#"(?i)\b(paste|auto ?fill|insert|cut|delete|dictation)\b"#, path) }
    /// Buttons that open a box on one page and publish what is in it on the next.
    public static func posts(_ target: Target) -> Bool { hit(#"(?i)^\s*(reply|comment|add (?:a )?comment|save changes)\b"#, target.label) }
    /// Apps where typed or pasted text can run as code. Matched broadly: a wrong match only costs a question.
    private static let codeApps = #"(?i)(term|shell|console|iterm|warp|kitty|ghostty|alacritty|wezterm|hyper|tabby|script|automator|vscode|vscodium|todesktop|cursor|windsurf|exafunction|jetbrains|com\.apple\.dt\.|xcode|zed|sublime|nova|textmate|bbedit|emacs|vim|android\.studio|anthropic|raycast|alfred|shortcuts|workflow|keyboardmaestro|hammerspoon|bettertouchtool|jupyter|rstudio|docker)"#
    /// The same in the other languages, matched on folded text (Words.fold).
    static let riskyAbroad = Words.pattern(Words.risky)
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
    /// Characters that work like a key when they are typed: Enter, Delete, Escape, the arrows.
    private static func presses(_ c: Unicode.Scalar) -> Bool { (c.value < 32 && ![9, 10, 13].contains(c.value)) || (127...159).contains(c.value) && c.value != 133 || (0xF700...0xF7FF).contains(c.value) }
    /// A drag that can lose or send something: onto a bin, or along a "slide to pay". What stands on a card that is moved does not matter.
    public static func dropAsks(_ from: String, _ to: String, place: Readers = .other, bundle: String = "") -> Bool {
        if undone(to, place, bundle) || (folders(bundle) && hit(#"(?i)\bbins?\b"#, to)), !hit(#"(?i)\b((?:slide|swipe|drag) to|power off)\b"#, from) { return false }
        let away = #"(?i)(?:\b(bin|trash|airdrop|delete|remove|erase)\b|^\W*applications\W*$)"#
        return hit(away, to) || hit(#"(?i)\b((?:slide|swipe|drag) to|power off|(?:to|into|onto) (?:the )?(?:bin|trash))\b"#, from)
    }
    /// What Claude calls a spot in the picture, without the words around the name: "the blue Post button at the bottom" is "Post".
    public static func bare(_ what: String) -> String {
        what.replacingOccurrences(of: #"(?i)\s+(?:at|in|on|near|next to|under|below|above|beside|inside|to)\s+(?:the|its|this|that)\b.*$"#, with: "", options: .regularExpression)
            .replacingOccurrences(of: #"(?i)\b(?:the|a|an|blue|green|red|orange|white|black|gr[ae]y|purple|big|small|little|large|round|main|button|icon|link|arrow|control|item|that says|says|called|named|labell?ed)\b"#, with: " ", options: .regularExpression)
            .split(whereSeparator: \.isWhitespace).joined(separator: " ")
    }
    /// Who reads what is written. `notes`: nobody else, and Return is a new line. `ai`: an AI that answers. `other`: it can reach people, and so it can below a film (`film`).
    public enum Readers: Sendable {
        case other, notes, ai, film
        var people: Bool { self == .other || self == .film }
    }
    /// Apps for notes, documents and boards.
    public static func writes(_ bundle: String) -> Bool { hit(#"(?i)^(com\.(apple\.(Notes|TextEdit|iWork\..*|Pages|Keynote|Numbers|freeform|reminders|Stickies)|microsoft\.(Word|Excel|Powerpoint)|figma\.Desktop|milanote\..*)|notion\.id|md\.obsidian|net\.shinyfrog\.bear)$"#, bundle) }
    public static func chats(_ bundle: String) -> Bool { hit(#"(?i)(whatsapp|mobilesms|telegram|signal|slack|discord|teams|messenger|\.mail$|outlook|spark|wechat|viber|naver\.line|skype|zoom\.xos|webex|mattermost|riot|element|zulip|beeper|facebook\.archon|thunderbird|airmail|mimestream|superhuman|facetime)"#, bundle) }
    /// Of these the apps for mails, where Forward only opens a draft.
    private static func letters(_ bundle: String) -> Bool { hit(#"(?i)(\.mail$|outlook|spark|thunderbird|airmail|mimestream|superhuman)"#, bundle) }
    /// A box for words to somebody, by its name.
    private static func talks(_ field: Target) -> Bool { hit(#"(?i)\b(messages?|comments?|reply|replies|chat|post|tweet|say|mail|status|caption|happening|mind)\b"#, field.label) }
    /// One line to look something up, not sent to anybody.
    public static func looksUp(_ field: Target) -> Bool {
        field.role == "search" || (field.isField && hit(#"(?i)^\W*search\b"#, field.label)) || (field.role == "field" && !talks(field) && hit(#"(?i)\b(search|find|filter|address|url|website|go to|query)\b"#, field.label))
    }
    /// The text of a mail, of a film's description or of notes, where Return is only a new line. Apple Mail writes its mails on a page of its own.
    private static func letter(_ field: Target?, _ bundle: String) -> Bool {
        guard let field else { return false }
        if hit(#"(?i)^com\.apple\.mail$"#, bundle) { return field.role == "AXWebArea" }
        return field.role == "textarea" && !chats(bundle) && hit(#"(?i)\b(?:message|e-?mail) body\b|\b(?:description|summary|biography|tell viewers)\b|^\W*(?:notes?|bio)\W*$"#, field.label)
    }
    /// Apps in which nothing can be sent to anybody: files, pictures, music, film and 3D.
    private static func quiet(_ bundle: String) -> Bool {
        hit(#"(?i)^(com\.apple\.(finder|preview|photos|photobooth|music|tv|podcasts|ibooksx|quicktimeplayerx|voicememos|calculator|maps|weather|clock|stocks|dictionary|fontbook|ical|garageband.*|imovie.*|finalcut.*|logic.*|motionapp)|com\.(adobe|blackmagic-design|epicgames|spotify|colliderli|lemon|bytedance)\..*|org\.(blenderfoundation|videolan)\..*)$"#, bundle)
    }
    /// Apps for film, pictures, sound and 3D. Command Z brings back what was deleted there.
    public static func edits(_ bundle: String) -> Bool { hit(#"(?i)^(com\.(blackmagic-design\.(davinciresolve|fusion)|adobe\.(photoshop|premiere|aftereffects|illustrator|indesign|audition|animate)|apple\.(finalcut|motionapp|logic|garageband|imovie)|lemon\.)|org\.blenderfoundation\.)"#, bundle) }
    /// Programs in which the picture never stands still: a film plays, a scene is drawn all the time.
    public static func moves(_ bundle: String) -> Bool { edits(bundle) || hit(#"(?i)^com\.epicgames\."#, bundle) }
    /// Programs for film in which a bin is a folder.
    private static func folders(_ bundle: String) -> Bool { hit(#"(?i)^com\.(blackmagic-design|adobe\.premiere)"#, bundle) }
    /// Work on a timeline or a canvas. A project, a preset, a cache and a file do not come back, so they are left out.
    private static func edited(_ label: String) -> Bool {
        let path = label.components(separatedBy: " > "), inside = path.count > 1 ? path.dropFirst().joined(separator: " > ") : label     // "Timeline > Delete Track" deletes no timeline
        return hit(#"(?i)^(?:edit|clip|trim|timeline|sequence|layer|image|object|mesh|mark|color|fusion) >.*\b(?:delete|remove|clear|reset|replace|overwrite|merge|convert)\b|\bripple (?:delete|overwrite)\b|\b(?:delete|remove|clear|reset|replace|overwrite)\b.*\b(?:selected|selection|clips?|tracks?|gaps?|markers?|flags?|keyframes?|transitions?|effects?|filters?|attributes?|grades?|nodes?|composition|layers?|masks?|shapes?|objects?|pixels|artboards?|guides?|automation|background|noise|silence|tool|in and out|edits?|angles?|strokes?|titles?|subtitles?|captions?|regions?|freeze frame|motion blur|vertices|edges?|faces?|geometry|segments?|strips?|modifiers?|constraints?|drivers?|channels?|bones?|points?|curves?|frames?)\b|^\W*reset\W*$"#, label)
            && !hit(#"(?i)\b(?:purge|permanent(?:ly)?|forever|projects?|databases?|librar(?:y|ies)|events?|presets?|templates?|caches?|prox(?:y|ies)|stills?|gallery|files?|media|disk|accounts?|preferences|settings|shortcuts|workspaces?|versions?|history|cloud|timelines?|backups?|bins?|folders?|albums?|layouts?|users?|assets?)\b"#, inside)
    }
    /// Notes and boards keep what is deleted, and command Z brings it back.
    private static func undone(_ label: String, _ place: Readers, _ bundle: String = "", said: String = "") -> Bool {
        // A box that asks before it deletes does so because this is no small thing.
        if edits(bundle) { return said.isEmpty && (edited(label) || (folders(bundle) && hit(#"(?i)^\W*(?:move|add)\b.*\bto\b.*\bbins?\b"#, label))) }
        return place == .notes && hit(#"(?i)\b(delete|remove|trash|bin)\b"#, label) && !hit(#"(?i)\b(permanent(?:ly)?|forever|empty|accounts?|workspace|team|everyone|members?|users?|access)\b"#, label)
    }
    /// The few keys that ask: they send, delete, end the session or eject a disk. All others only write, move, open or mark, or can be undone.
    private static func critical(_ keys: [String], _ focus: Target?, _ bundle: String, _ place: Readers) -> Bool {
        guard let last = keys.last else { return true }
        let with = Set(keys.dropLast()), field = focus?.isField == true
        switch last {
        case "return": return !with.isDisjoint(with: ["cmd", "ctrl"]) && (place.people || (place != .ai && focus.map(talks) == true)) && !quiet(bundle)     // with shift or option it is a new line
        // Final Cut and iMovie throw files away with the command key.
        case "delete", "forwarddelete": return edits(bundle) ? !field && with.contains("cmd") && hit(#"(?i)^com\.apple\."#, bundle) : with.count > 1 || !(field || place == .notes)
        case "q": return with.contains("cmd") && with.count > 1
        case "escape": return with.count > 2
        case "e": return with == ["cmd"] && hit(#"(?i)^com\.apple\.finder$"#, bundle)
        case "d": return with == ["cmd", "shift"] && chats(bundle)
        case "1", "3": return with == ["shift"] && !field && place.people && (chats(bundle) || Policy.isBrowser(bundle))     // in a mail page # deletes and ! reports
        case "space": return with.contains("cmd") && !with.contains("ctrl")
        default: return false
        }
    }

    /// What only a real click may confirm: money, access, running code, and what is gone for good. For everything else a spoken yes is enough.
    public static func handOnly(_ step: Step, _ label: String, bundle: String, place: Readers = .other, said: String = "") -> Bool {
        let label = read(Target(role: "", label: label)).label
        if runsCode(bundle) || Policy.alwaysAsks(bundle) || final(said) { return true }
        if answers(bundle), case .click = step, permits(Target(role: "button", label: label), said: said) || ships(Target(role: "button", label: label)) { return true }
        if agreed(label, said) { return lasting(said, bundle, place) }
        switch step {
        case .type: return false
        case .key(let keys):
            let combo = combo(keys)
            return !["return", "cmd+return", "shift+return", "cmd+shift+return", "cmd+shift+d", "cmd+v", "cmd+delete", "delete", "forwarddelete", "space"].contains(combo) || lasting(label, bundle, place)
        default: return lasting(label, bundle, place)
        }
    }
    /// The same for a drag: onto a bin it can be taken back, along a "slide to pay" not.
    public static func handOnly(from: String, to: String, bundle: String, place: Readers = .other) -> Bool {
        runsCode(bundle) || Policy.alwaysAsks(bundle) || hit(#"(?i)\b((?:slide|swipe|drag) to|power off|erase|format)\b"#, from + " " + to) || hit(#"(?i)^\W*applications\W*$"#, to) || (!hit(#"(?i)\b(bin|trash|airdrop)\b"#, from + " " + to) && lasting(to, bundle, place))
    }
    /// A box that says so itself: nobody can take this back.
    public static func final(_ said: String) -> Bool { hit(#"(?i)\b(permanent(?:ly)?|forever|(?:can ?not|can['’]?t|no) (?:be )?(?:undone|undo|recover(?:ed)?|restored?)|(?:will|may) be lost)\b"#, said) }
    /// Money, access, and everything that nobody can take back. Finder, Mail, Photos, notes and boards keep for a while what is deleted.
    private static func lasting(_ label: String, _ bundle: String, _ place: Readers) -> Bool {
        if sends(Target(role: "button", label: label)) { return false }
        if hit(costs, label) || hit(priced, label) || launches(label) { return true }
        if hit(#"(?i)\b(pay|payment|charged?|buy|purchase|check ?out|orders?|subscribe|transfer|withdraw|donate|deposit|sell|trade|bid|bet|swap|convert|book|booking|reserve|reservation|confirm|(?:sign|log)[- ]?(?:in|out|off)|log[- ]?on|continue with|authorize|allow|grant|approve|accept|agree|install|uninstall|deploy|merge|accounts?|subscription|membership|access|permissions?)\b"#, label) { return true }
        if hit(#"(?i)\b(discard|don['’]?t save|without saving|erase|format|reset|overwrite|replace|shut down|restart|force quit|quit anyway|permanent(?:ly)?|forever|for everyone|empty|clear|purge)\b"#, label) { return true }
        if hit(#"(?i)\b(delet(?:e|ed|ing)|remov(?:e|ed|ing))\b"#, label) { return !(place == .notes || writes(bundle) || hit(#"(?i)^com\.apple\.(finder|mail|photos)$"#, bundle)) }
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
        let k = Router.key(label.components(separatedBy: " > ").last ?? label)
        let reach = ["send": "Send it", "send now": "Send it", "send message": "Send the message", "send email": "Send the email", "reply": "Send the reply", "send reply": "Send the reply"][k]
        let short = ["post": "Post it", "post now": "Post it", "tweet": "Post it", "share": "Share it", "publish": "Publish it", "submit": "Submit it", "schedule": "Schedule it", "comment": "Post the comment",
                     "delete": "Delete it", "remove": "Remove it", "discard": "Throw it away", "don t save": "Close it without saving"][k]
        if let reach { return "\(reach) \(who.map { "to \(plain($0))" } ?? place)?" }
        return "\(short ?? "Click “\(plain(label))”") \(place)?"
    }

    /// A name for the list, not longer than this. What would ask stays in it wherever it stands, so "… and delete my account" cannot hide behind a long friendly sentence.
    public static func brief(_ label: String, _ most: Int = 120) -> String {
        guard label.count > most else { return label }
        let head = String(label.prefix(most)), rest = label.dropFirst(most - 20)
        guard !risky(head), risky(String(rest)) else { return head }
        var at = rest.startIndex, parts: [String] = []
        while parts.count < 4, let r = [risky, costs, airs, firm].compactMap({ rest.range(of: $0, options: .regularExpression, range: at..<rest.endIndex) }).min(by: { $0.lowerBound < $1.lowerBound }), !r.isEmpty {
            let end = rest.index(r.upperBound, offsetBy: 12, limitedBy: rest.endIndex) ?? rest.endIndex
            parts.append(String(rest[r.lowerBound..<end])); at = end
        }
        return ([String(label.prefix(most / 3))] + (parts.isEmpty ? [String(rest.suffix(most / 2))] : parts)).joined(separator: " … ")
    }

    /// A name for a question: short, on one line, with nothing invisible in it.
    public static func plain(_ text: String, _ most: Int = 60) -> String { let s = shown(text), end = most / 3 + 1; return s.count > most ? s.prefix(most - end - 3) + " … " + s.suffix(end) : s }
    static func shown(_ text: String) -> String {
        // WhatsApp puts a mark for left-to-right writing before every name. It changes nothing in what is shown here, so it is left out.
        String(String.UnicodeScalarView(text.unicodeScalars.filter { ![0x200E, 0x200F, 0x061C].contains($0.value) }.map { hidden($0) ? "·" : ["“", "”", "„", "‟"].contains($0) ? "'" : $0 }))
    }
    /// The name a rule looks at. Soft hyphens, marks without width and letters in fancy forms change nothing for the eye, so they change nothing here either.
    static func read(_ t: Target) -> Target {
        let s = String(String.UnicodeScalarView(t.label.unicodeScalars.filter { $0.properties.generalCategory != .format && !$0.properties.isVariationSelector })).precomposedStringWithCompatibilityMapping
        return s == t.label ? t : Target(role: t.role, label: s, checked: t.checked, rect: t.rect)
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

    static func hit(_ pattern: String, _ text: String) -> Bool { text.range(of: pattern, options: .regularExpression) != nil }
    /// For the Words patterns: no case, no accents, one kind of apostrophe.
    static func hitFolded(_ pattern: String, _ text: String) -> Bool { hit(pattern, Words.fold(text).replacingOccurrences(of: "’", with: "'")) }
    /// A label that asks first in any language.
    public static func risky(_ label: String) -> Bool {
        let end = label.components(separatedBy: " > ").last ?? label
        return hit(risky, label) || hit(costs, label) || hit(airs, label) || hit(deeds, end) || hit(whole, end) || hitFolded(riskyAbroad, label)
    }
    /// A button that only says OK, in a box that says something is gone, paid or sent.
    private static func agreed(_ label: String, _ said: String) -> Bool { hit(agrees, label) && hit(grave, said) }
    public static func agrees(_ label: String) -> Bool { hit(agrees, label) }
    static func closes(_ label: String) -> Bool { hit(closes, label) }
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
    public static func sendDetail(_ all: [(Target, String)]) -> String? {
        let fields = all.filter { !guarded($0.0, $0.1) }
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

    /// Whether the words on something ask before it is pressed.
    private static func serious(_ t: Target, _ weight: Weight, _ waiting: Bool) -> Bool {
        switch weight {
        // "Reply All" opens a mail to write, and where words stand in a box already it can be the last step.
        case .all: (risky(t.label) && (waiting || !hit(#"(?i)(?:^|> )\W*reply (?:to )?all\W*$"#, t.label))) || (waiting && hit(opens, t.label))
        case .title: hit(firm, t.label) || hitFolded(sendsAbroad, t.label) || (t.role != "link" && (hit(joined, t.label) || (!hit(asked, t.label) && (phrase(t.label) || risky(t.label.split(separator: " ").prefix(3).joined(separator: " "))))))
        case .line: hit(firm, t.label) || hitFolded(sendsAbroad, t.label) || hit(#"(?i)^\W*(?:subscribe|purchase|check ?out|order|reserve|deposit|sell)\b|\b(?:pay|buy|book|order|subscribe|install) now\b"#, t.label)
        case .name: risky(t.label) && !given(t.label)
        case .none: false
        }
    }

    /// `focus` is the field that has the keyboard, when known.
    /// `drafting` says that words may stand in a box of the window. Then a button without a name could send them, and so could Return. `place` says who would read them.
    /// `said` is what the box around the button says, when there is something to choose.
    public static func check(_ step: Step, target: Target?, focus: Target?, bundle: String, drafting: Bool = true, place: Readers = .other, said: String = "") -> Verdict {
        let waiting = drafting && place.people, name = target?.label ?? "", target = target.map(read), focus = focus.map(read)     // `name` is for the question: what is hidden in it is shown
        switch step {
        case .click:
            guard let target else { return .deny("That control is gone.") }
            // A click into a field only puts the cursor there.
            if target.isField, !runsCode(bundle) { return .allow }
            // What ChatGPT asks leave for it may do on this Mac from then on.
            if answers(bundle), permits(target, said: said) || ships(target) { return .confirm("Click “\(plain(name))”?") }
            // A picture of an arrow or a plane is the button that sends, wherever words are waiting.
            if target.label.isEmpty || (Router.key(target.label).isEmpty && target.label.unicodeScalars.contains { "➤➢➣➜➔→⇨↑⬆↗⏎↵✈📤📨".unicodeScalars.contains($0) }) { return waiting || runsCode(bundle) || chats(bundle) ? .confirm("Click a \(target.role) with no name?") : .allow }
            // The question goes to an AI, not to a person.
            if place == .ai, hit(#"(?i)^\s*(send|submit|ask)(?: (?:message|prompt|question|task|now|to (?:chatgpt|codex)))?\W*$"#, target.label) { return .allow }
            // The Bin in a sidebar only shows what is in it. A button of that name throws something away.
            if ["trash", "bin"].contains(Router.key(target.label)), target.role != "button" { return .allow }
            if undone(target.label, place, bundle, said: said), !final(said) { return .allow }
            // These open a menu of macOS, a box or change a list of the owner's own. In that box the same word gives something away.
            if said.isEmpty, quiet(bundle) && hit(#"(?i)^com\.apple\."#, bundle) ? Router.key(target.label) == "share" : place == .film && hit(#"(?i)^\W*(?:share|subscribe to (?!.*\b(?:premium|music|tv|plan|membership)\b).+|remove from (?!.*\b(?:history|group|channel|family|team|account)\b).+)$"#, target.label) { return .allow }
            let weight = weight(target, bundle, place, said)
            let ask = serious(target, weight, waiting) || (runsCode(bundle) && runs(target.label)) || (chats(bundle) && !letters(bundle) && target.role != "menuitem" && hit(#"(?i)^\s*forward\W*$"#, target.label))     // the entry of a menu only opens the list of chats
                || agreed(target.label, said) || (target.role != "link" && weight != .none && hit(priced, target.label)) || (target.role != "row" && hit(#"(?i)^\W*airdrop\W*$"#, target.label)) || (["button", "menuitem"].contains(target.role) && launches(target.label)) || (hit(#"(?i)^com\.apple\.appstore$"#, bundle) && hit(#"(?i)^\W*(get|update(?: all)?|open in .*)\W*$"#, target.label))
            return ask ? .confirm("Click “\(plain(name))”?") : .allow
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
            if text.unicodeScalars.contains(where: presses) { return .deny("There is an invisible key in that text, such as Enter or Delete.") }
            if Policy.isBrowser(bundle), focus.map({ $0.role != "textarea" }) ?? true, runsAsCode(text) { return .deny("That text would run as code in the browser.") }
            // Words to people stay words to people on a page for notes: a comment.
            let read = place.people || (place != .ai && focus.map(talks) == true)
            // Tab goes to the next button, and the space after it presses that one.
            if text.contains("\t"), read || place == .ai, !quiet(bundle) { return .confirm("Type this with a Tab in it? It can go to a button and press it.") }
            if text.contains(where: \.isNewline), read, !quiet(bundle), !letter(focus, bundle), focus.map(looksUp) != true { return .confirm("Type several lines? Line breaks can send a message.") }
            return .allow
        case .key(let keys):
            // Cmd+R runs the program in code apps.
            if harmless(keys, bundle: bundle) { return .allow }
            let combo = combo(keys), own = keys.joined(separator: "+"), press = own == "return" || combo != "return" ? "Press Return? It can send or submit." : "Press \(own)? It works like Return and can send or submit."
            if runsCode(bundle), own != combo, combo == "return" { return .confirm("Press \(own)?") }
            if runsCode(bundle) { return .confirm(combo == "cmd+v" ? "Paste here? It can run or send something." : combo == "return" ? "Press Return? It can send or submit." : "Press \(combo)?") }
            if combo == "return" {
                // Without a button under the cursor Return is a new line, a new name or opens what is chosen.
                let calm = place == .notes || quiet(bundle) || letter(focus, bundle) || (place == .ai && answers(bundle))
                guard let focus else { return calm ? .allow : .confirm(press) }
                if focus.isField {
                    // Looking something up, a new line in a note, a new name for a file, or a question to an AI.
                    if looksUp(focus) || place == .ai || (place == .notes && !talks(focus)) || (calm && place != .notes) || hit(#"(?i)^\W*(?:to|cc|bcc) recipients\W*$"#, focus.label) { return .allow }
                    if !drafting, !talks(focus), !chats(bundle) { return .allow }
                } else if calm || !(focus.label.isEmpty || chats(bundle) || waiting), !serious(focus, weight(focus, bundle, place), waiting), !agreed(focus.label, said) { return .allow }     // it presses what has the keyboard
                return .confirm(press)
            }
            // Space on a button presses it.
            if combo == "space", let focus, !focus.isField { return serious(focus, weight(focus, bundle, place), false) || agreed(focus.label, said) || (focus.role == "button" && focus.label.isEmpty && waiting) ? .confirm("Press space?") : .allow }
            return critical(Keys.same(keys), focus, bundle, place) ? .confirm("Press \(combo)?") : .allow
        case .open(let name): return checkOpen(app: name, bundle: "", alias: nil, request: "")
        case .web(let site, let query): return checkWeb(site, query, request: "")
        case .scroll, .glide, .notifications, .back, .take, .look, .read, .see, .windows, .window, .note, .hard, .say, .done: return .allow
        }
    }
}
