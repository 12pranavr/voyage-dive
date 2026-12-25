import Foundation

/// How far Jarvis may go in an app: ordinary apps and browsers in full, code apps only by pressing things, passwords and approvals never. `talk` is the narrow way to deal with Claude, see `Claude`.
public enum Reach: Equatable, Sendable { case none(String), look(String), talk(String), press(String), full }
/// What a step needs: only looking, which includes scrolling, pressing one thing, or everything.
public enum Need: Sendable { case look, press, full }

public enum Policy {
    private static func hit(_ pattern: String, _ text: String) -> Bool { text.range(of: "(?i)" + pattern, options: .regularExpression) != nil }

    static let secrets = #"(1password|agilebits|bitwarden|keychain|com\.apple\.passwords|dashlane|lastpass|keepass|enpass|nordpass|proton\.pass|strongbox|authenticator|authy)"#
    /// Permission windows, whatever else is Claude's, and the app that asks the owner: none of their questions may be answered by Jarvis.
    static let approvals = #"(securityagent|localauthentication|coreauth|coreservicesuiagent|usernotificationcenter|loginwindow|screensaver|com\.anthropic\.|in\.voyage\.(hands|advance|dive))"#
    static let browsers = #"(safari|chrome|chromium|firefox|mozilla|brave|edgemac|vivaldi|opera|thebrowser|comet|duckduckgo|orion|zen-browser|librewolf|torbrowser|tor-browser|com\.openai\.atlas)"#

    public static func isBrowser(_ bundle: String) -> Bool { hit(browsers, bundle) }

    public static func reach(_ bundle: String) -> Reach {
        if bundle.isEmpty { return .look("this program has no name macOS can check") }
        if Claude.app(bundle) { return .talk("what it asks is for the owner alone") }
        if hit(approvals, bundle) { return .none("that window is for the owner alone") }
        if hit(secrets, bundle) { return .none("that app holds passwords") }
        if hit(moneyApps, bundle) { return .look("it is about money, and that stays in the owner's hands") }
        if Safety.runsCode(bundle) { return .press("typed text could run as code there") }
        return .full
    }
    /// Why a step may not be done in an app. Nil means it may.
    public static func stops(_ bundle: String, _ need: Need) -> String? {
        switch reach(bundle) {
        case .none(let why): return why
        case .look(let why): return need == .look ? nil : "I only look there, because \(why)"
        case .talk(let why): return need == .look ? nil : "I only look, open a chat, write and send, because \(why)"
        case .press(let why): return need == .full ? "I only press things there, because \(why)" : nil
        case .full: return nil
        }
    }

    // MARK: web pages about money

    /// Whole site names, and names that are known under many addresses. No list can hold every bank, so buttons such as Pay or Transfer are asked everywhere as well.
    private static let moneySites = #"(^|\.)(sbi\.co\.in|sbi|kotak\.com|indusind\.com|netpnb\.com|pnbindia\.in|chase\.com|citi\.com|sc\.com|dbs\.com|n26\.com|monzo\.com|wise\.com|cash\.app|cred\.club|payu\.in|(checkout|buy|js|dashboard|billing|invoice)\.stripe\.com|(pay|payments|wallet)\.google\.com|npci\.org\.in|groww\.in|angelone\.in|5paisa\.com|dhan\.co|indmoney\.com|smallcase\.com|schwab\.com|fidelity\.com|kraken\.com|crypto\.com|okx\.com|bybit\.com|coinswitch\.co|irs\.gov|(incometax|gst|uidai|epfindia|digilocker)\.gov\.in)$"#
    private static let moneyNames = #"(bank|(^|[.-])(onlinesbi|hdfc|icici|idfc|hsbc|barclays|santander|wellsfargo|capitalone|americanexpress|natwest|sparkasse|revolut|paypal|venmo|payoneer|skrill|klarna|razorpay|paytm|phonepe|mobikwik|freecharge|billdesk|ccavenue|cashfree|instamojo|juspay|zerodha|upstox|robinhood|etrade|interactivebrokers|coinbase|binance|coindcx|wazirx|metamask|trustwallet))"#
    /// Apps of banks, wallets and brokers, by their own name for macOS.
    private static let moneyApps = #"([a-z]*bank(ing)?($|[.-])|(^|[.-])((onlinesbi|hdfc|icici|hsbc|barclays|santander|revolut|monzo|paypal|venmo|payoneer|skrill|klarna|razorpay|paytm|phonepe|mobikwik|zerodha|upstox|groww|robinhood|coinbase|binance|metamask|trustwallet|trezor|electrum)[a-z]*|wise|n26|kraken|exodus|ledger)($|[.-]))"#
    private static let moneyPaths = #"/(checkout|payments?|pay|netbanking|gp/buy)(/|\?|#|$)"#
    /// Places in a browser that show passwords or cards: its own pages for them, and the sites of password apps.
    private static let vaultPages = #"^((chrome|brave|edge|vivaldi|opera|arc|comet)://(password-manager|wallet|settings/(passwords|payments|autofill))|about:(logins|preferences#privacy))"#
    private static let vaultSites = #"(^|\.)(passwords\.google\.com|1password\.(com|eu|ca)|bitwarden\.(com|eu)|lastpass\.com|dashlane\.com|nordpass\.com|pass\.proton\.me|keepersecurity\.(com|eu)|roboform\.com|enpass\.io)$"#
    private static func isExtension(_ address: String) -> Bool { hit(#"^[a-z-]*extension://"#, address) }
    /// A page that shows passwords is not even read.
    public static func holdsSecrets(_ address: String, title: String = "") -> Bool {
        hit(vaultPages, address) || hit(vaultSites, (URLComponents(string: address)?.host ?? "").lowercased()) || (isExtension(address) && hit(secrets, title))
    }
    /// Why a page is only looked at. It goes by the address, and by a title that names online banking. Nil for every other page.
    public static func handsOff(_ address: String, title: String = "") -> String? {
        if holdsSecrets(address, title: title) { return "it holds passwords" }
        // An extension can be a password app or a wallet, and its address does not say which.
        if isExtension(address) { return "it belongs to a browser extension, which can hold passwords or money" }
        // There one press runs code in the page that is open next to it.
        if hit(#"^(devtools|chrome-devtools|view-source)://"#, address) { return "it is the workshop of the browser, where a press can run code" }
        let parts = URLComponents(string: address), host = (parts?.host ?? "").lowercased()
        if hit(moneySites, host) || hit(moneyNames, host) || hit(#"\b(net|internet|online|mobile)[ -]?banking\b"#, title) { return "it is about money, and that stays in the owner's hands" }
        if ["http", "https"].contains(parts?.scheme?.lowercased() ?? ""), hit(moneyPaths, parts?.path ?? "") { return "it is a payment page, and that stays in the owner's hands" }
        return nil
    }

    /// Pages for notes, documents and boards, where Return is a new line, and pages where an AI answers. Everywhere else words can reach people.
    public static func place(_ address: String) -> Safety.Readers {
        let parts = URLComponents(string: address), host = (parts?.host ?? "").lowercased()
        guard ["http", "https"].contains(parts?.scheme?.lowercased() ?? "") else { return .other }
        func on(_ sites: [String]) -> Bool { sites.contains { host == $0 || host.hasSuffix("." + $0) } }
        if on(["milanote.com", "notion.so", "notion.com", "keep.google.com", "figma.com", "miro.com", "canva.com", "evernote.com", "onenote.com", "overleaf.com", "tldraw.com", "excalidraw.com", "localhost"]) { return .notes }
        if ["youtube.com", "www.youtube.com", "m.youtube.com"].contains(host) { return .film }
        if host == "docs.google.com" { return (parts?.path ?? "").hasPrefix("/forms") ? .other : .notes }
        return on(["chatgpt.com", "gemini.google.com", "aistudio.google.com", "notebooklm.google.com", "perplexity.ai", "copilot.microsoft.com", "grok.com", "chat.deepseek.com", "meta.ai"]) ? .ai : .other
    }

    /// What people call a site, and whether it is one where words go straight to somebody.
    public static func site(_ address: String) -> (name: String, chat: Bool)? {
        guard var host = URLComponents(string: address)?.host?.lowercased(), !host.isEmpty else { return nil }
        if host.hasPrefix("www.") { host = String(host.dropFirst(4)) }
        let known: [(String, String, Bool)] = [("web.whatsapp.com", "WhatsApp", true), ("web.telegram.org", "Telegram", true), ("messenger.com", "Messenger", true), ("messages.google.com", "Messages", true), ("chat.google.com", "Google Chat", true),
            ("mail.google.com", "Gmail", true), ("slack.com", "Slack", true), ("discord.com", "Discord", true), ("teams.microsoft.com", "Teams", true), ("linkedin.com", "LinkedIn", false), ("instagram.com", "Instagram", false),
            ("facebook.com", "Facebook", false), ("youtube.com", "YouTube", false), ("x.com", "X", false), ("twitter.com", "X", false), ("reddit.com", "Reddit", false), ("threads.com", "Threads", false), ("threads.net", "Threads", false)]
        return known.first { host == $0.0 || host.hasSuffix("." + $0.0) }.map { ($0.1, $0.2) } ?? (host, false)
    }

    /// Pages of the browser itself that can switch protections off or let something in, like System Settings for the Mac.
    public static func isSettings(_ address: String) -> Bool { hit(#"^(chrome|brave|edge|vivaldi|opera|arc|comet)://(settings|flags|extensions|policy|inspect|apps|components)|^about:(config|addons|preferences|policies|debugging)"#, address) }

    /// The menus of a browser also list pages that were open once, bookmarks and people. Only its own commands are told, the ones with keys or made of nothing but such words.
    public static func isCommand(_ name: String, in menu: String, key: Bool) -> Bool {
        guard hit(#"^\W*(history|bookmarks?|favou?rites|profiles?|people|tabs?|window|verlauf|lesezeichen|profile|fenster|historique|signets|profils|fen[eê]tre|historial|marcadores|perfiles|ventana)\W*$"#, menu), !key else { return true }
        let own = Set("home back forward new tab tabs to the right left select next previous duplicate mute unmute site pin unpin group ungroup close other others move window windows search reopen closed last show full history all bookmark bookmarks favourites favorites manager bar this page clear browsing data recently visited guest add profile profiles edit customise customize name minimise minimize zoom fill center centre bring front enter exit screen downloads extensions task split view with arrange tile halves quarters top bottom remove from set up merge into earlier today manage folder open in s".split(separator: " ").map(String.init))
        let words = Router.key(name).split(separator: " ")
        return !words.isEmpty && words.allSatisfy { own.contains(String($0)) }
    }

    /// Windows that are never in a picture of the screen.
    public static func unseen(_ bundle: String) -> Bool { hit(secrets, bundle) || hit(#"(securityagent|localauthentication|coreauth)"#, bundle) }

    /// System Settings can switch protections off, so there every click is asked, whatever the owner chose for other apps.
    public static func alwaysAsks(_ bundle: String) -> Bool { hit(#"(systempreferences|systemsettings|diskutility|migrateassistant)"#, bundle) }
}

/// One line from Claude that does something on the screen.
public enum Command: Equatable, Sendable {
    case step(Step), double(Int), right(Int), hover(Int), menu([String]), drag(Int, Int), place(String), minimize(all: Bool), media(String)
    /// A spot in the last picture of the screen, for things that have no name macOS can tell. The words say what Claude saw there.
    case tap(Double, Double, count: Int, right: Bool, String), swipe(Double, Double, Double, Double, String)
    /// Scrolls one part of a window: so many lines down and to the side, over this spot. A timeline, a list of chats, a panel. Without a spot: where a plain scroll would.
    case wheel(down: Int, side: Int, at: CGPoint?)

    /// A key held down with the mouse. Command adds a thing to what is chosen, Shift chooses everything up to it, Option makes a copy while dragging.
    public enum Hold: String, Sendable { case cmd, shift, option }

    /// `named` is the line written as a click, for the name checks in Step. `other` is the same for where a drag ends.
    public struct Parsed: Equatable, Sendable {
        public let command: Command, named: String, other: String
        public var hold: Hold?
        init(command: Command, named: String, other: String) { self.command = command; self.named = named; self.other = other }
    }

    /// The media keys of the keyboard, by the number macOS gives them.
    public static let medias: [String: Int32] = ["louder": 0, "quieter": 1, "brighter": 2, "darker": 3, "mute": 7, "play": 16, "next": 17, "previous": 18]
    public static let places = ["left", "right", "top", "bottom", "full", "center"]

    /// Words and quoted strings. Nil when a quote is left open.
    static func tokens(_ line: String) -> [(text: String, quoted: Bool)]? {
        var out: [(String, Bool)] = [], part = "", inside = false, escaped = false
        for c in line {
            if inside {
                part.append(c)
                if escaped { escaped = false } else if c == "\\" { escaped = true } else if c == "\"" { inside = false; guard let t = Step.unquote(part) else { return nil }; out.append((t, true)); part = "" }
            } else if c == "\"" { if !part.isEmpty { return nil }; inside = true; part = "\"" }
            else if c == " " { if !part.isEmpty { out.append((part, false)); part = "" } }
            else { part.append(c) }
        }
        if inside { return nil }
        if !part.isEmpty { out.append((part, false)) }
        return out
    }
    private static func click(_ n: Int, _ name: String) -> String? { (try? JSONEncoder().encode(name)).map { "click \(n) " + String(decoding: $0, as: UTF8.self) } }

    /// The quoted field name in: type 5 "To" "text". Nil when the line names no field.
    public static func fieldName(_ raw: String) -> String? {
        guard let t = tokens(raw.trimmingCharacters(in: .whitespacesAndNewlines)), t.count == 4, t[0].text.lowercased() == "type", t[2].quoted, t[3].quoted else { return nil }
        return (try? JSONEncoder().encode(t[2].text)).map { String(decoding: $0, as: UTF8.self) }
    }

    public static func parse(_ raw: String) -> Parsed? {
        let line = raw.trimmingCharacters(in: .whitespacesAndNewlines)
        guard let t = tokens(line), let verb = t.first, !verb.quoted else { return nil }
        let rest = String(line.dropFirst(verb.text.count)).trimmingCharacters(in: .whitespaces)
        switch verb.text.lowercased() {
        case "double", "right", "hover":
            guard case .click(let n)? = Step.parse("click " + rest) else { return nil }
            let c: Command = switch verb.text.lowercased() { case "double": .double(n); case "right": .right(n); default: .hover(n) }
            return Parsed(command: c, named: "click " + rest, other: "")
        case "menu":
            let path = t.dropFirst()
            guard (2...5).contains(path.count), path.allSatisfy({ $0.quoted && !Router.key($0.text).isEmpty }) else { return nil }
            return Parsed(command: .menu(path.map(\.text)), named: line, other: "")
        case "drag":
            guard t.count == 6, let a = Int(t[1].text), let b = Int(t[4].text), a > 0, b > 0, t[2].quoted, t[5].quoted, t[3].text == "to",
                  let from = click(a, t[2].text), let to = click(b, t[5].text) else { return nil }
            return Parsed(command: .drag(a, b), named: from, other: to)
        case "minimize":
            guard rest.isEmpty || rest == "all" else { return nil }
            return Parsed(command: .minimize(all: rest == "all"), named: line, other: "")
        case "media":
            guard medias[rest] != nil else { return nil }
            return Parsed(command: .media(rest), named: line, other: "")
        case "tap", "doubletap", "righttap":
            guard t.count == 4, let x = Double(t[1].text), let y = Double(t[2].text), x.isFinite, y.isFinite, t[3].quoted, !Router.key(t[3].text).isEmpty else { return nil }
            let verb = verb.text.lowercased()
            return Parsed(command: .tap(x, y, count: verb == "doubletap" ? 2 : 1, right: verb == "righttap", t[3].text), named: line, other: "")
        case "with":
            // Option is only for dragging. A click with it downloads a link.
            guard t.count > 3, let hold = Hold(rawValue: t[1].text.lowercased()), !t[1].quoted, !t[2].quoted,
                  var inner = parse(String(rest.dropFirst(t[1].text.count))), inner.hold == nil else { return nil }
            switch inner.command {
            case .step(.click), .tap(_, _, count: 1, right: false, _): guard hold != .option else { return nil }
            case .drag, .swipe: guard hold != .cmd else { return nil }
            default: return nil
            }
            inner.hold = hold
            return inner
        case "scroll" where t.count == 6 || ["left", "right"].contains(t.count > 1 ? t[1].text.lowercased() : ""):
            guard t.count == 3 || t.count == 6, t.allSatisfy({ !$0.quoted }), let n = Int(t[2].text), (1...60).contains(n) else { return nil }
            var spot: CGPoint?
            if t.count == 6 { guard t[3].text == "at", let x = Double(t[4].text), let y = Double(t[5].text), x.isFinite, y.isFinite else { return nil }; spot = CGPoint(x: x, y: y) }
            guard let way = ["down": (n, 0), "up": (-n, 0), "right": (0, n), "left": (0, -n)][t[1].text.lowercased()] else { return nil }
            return Parsed(command: .wheel(down: way.0, side: way.1, at: spot), named: line, other: "")
        case "swipe":
            guard t.count == 6, let n = Optional(t[1...4].compactMap { Double($0.text) }), n.count == 4, n.allSatisfy(\.isFinite), t[5].quoted, !Router.key(t[5].text).isEmpty else { return nil }
            return Parsed(command: .swipe(n[0], n[1], n[2], n[3], t[5].text), named: line, other: "")
        case "place":
            guard t.count == 2, places.contains(t[1].text) else { return nil }
            return Parsed(command: .place(t[1].text), named: line, other: "")
        default:
            guard let step = Step.parse(line) else { return nil }
            switch step {
            case .click, .type, .key, .scroll, .open, .window: return Parsed(command: .step(step), named: line, other: "")
            case .glide(_, let toEnd) where toEnd: return Parsed(command: .step(step), named: line, other: "")
            // The rest needs a brain of its own, a picture or a web page. Claude has better tools for those.
            default: return nil
            }
        }
    }
}

/// When a real person's hand is on the mouse. A resting finger does not count, a push does.
public struct Takeover: Sendable {
    public static let push = 160.0
    private var travelled = 0.0, since = 0.0
    public init() {}
    public mutating func moved(_ dx: Double, _ dy: Double, at time: Double) -> Bool {
        if time - since > 1 { travelled = 0; since = time }
        travelled += (dx * dx + dy * dy).squareRoot()
        return travelled > Self.push
    }
}

/// Keys a game may get: the ones people play with. Nothing that makes a shortcut, leaves the game or answers a window.
public enum Game {
    /// Why no game is played there. In a game nothing asks, so it never goes on where words, money or settings are.
    public static func stops(_ bundle: String, _ address: String?) -> String? {
        if Safety.chats(bundle) || Safety.runsCode(bundle) || Policy.alwaysAsks(bundle) || (Safety.answers(bundle) && !Policy.isBrowser(bundle)) { return "that app is no game" }
        guard let address else { return Policy.isBrowser(bundle) ? "I cannot tell which page this is" : nil }
        return Policy.handsOff(address) ?? (Policy.site(address)?.chat == true || Policy.isSettings(address) || Claude.page(address) ? "that page is no game" : nil)
    }
    /// The things in the window that a click of the game never hits: "Buy now" in the middle of it.
    public static func hands(off all: [Target]) -> [CGRect] { all.filter { Safety.check(.click(1), target: $0, focus: nil, bundle: "game", drafting: false) != .allow }.map { $0.rect.insetBy(dx: -4, dy: -4) } }
    public static let keys: [String: UInt16] = Keys.codes.filter { $0.key.count == 1 || ["left", "right", "up", "down", "space"].contains($0.key) }
}
