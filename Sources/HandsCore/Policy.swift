import Foundation

/// How far Jarvis may go in an app: ordinary apps and browsers in full, code apps only by pressing things, passwords and approvals never.
public enum Reach: Equatable, Sendable { case none(String), look(String), press(String), full }
/// What a step needs: only looking, which includes scrolling, pressing one thing, or everything.
public enum Need: Sendable { case look, press, full }

public enum Policy {
    private static func hit(_ pattern: String, _ text: String) -> Bool { text.range(of: "(?i)" + pattern, options: .regularExpression) != nil }

    static let secrets = #"(1password|agilebits|bitwarden|keychain|com\.apple\.passwords|dashlane|lastpass|keepass|enpass|nordpass|proton\.pass|strongbox|authenticator|authy)"#
    /// Permission windows, Claude's own app, and the app that asks the owner: none of their questions may be answered by Jarvis.
    static let approvals = #"(securityagent|localauthentication|coreauth|coreservicesuiagent|usernotificationcenter|loginwindow|screensaver|com\.anthropic\.|in\.voyage\.(hands|advance|dive))"#
    static let browsers = #"(safari|chrome|chromium|firefox|mozilla|brave|edgemac|vivaldi|opera|thebrowser|comet|duckduckgo|orion|zen-browser|librewolf|torbrowser|tor-browser|com\.openai\.atlas)"#

    public static func isBrowser(_ bundle: String) -> Bool { hit(browsers, bundle) }

    public static func reach(_ bundle: String) -> Reach {
        if bundle.isEmpty { return .look("this program has no name macOS can check") }
        if hit(approvals, bundle) { return .none("that window is for the owner alone") }
        if hit(secrets, bundle) { return .none("that app holds passwords") }
        if Safety.runsCode(bundle) { return .press("typed text could run as code there") }
        return .full
    }
    /// Why a step may not be done in an app. Nil means it may.
    public static func stops(_ bundle: String, _ need: Need) -> String? {
        switch reach(bundle) {
        case .none(let why): return why
        case .look(let why): return need == .look ? nil : "I only look there, because \(why)"
        case .press(let why): return need == .full ? "I only press things there, because \(why)" : nil
        case .full: return nil
        }
    }

    // MARK: web pages about money

    /// Whole site names, and names that are known under many addresses. No list can hold every bank, so buttons such as Pay or Transfer are asked everywhere as well.
    private static let moneySites = #"(^|\.)(sbi\.co\.in|sbi|kotak\.com|indusind\.com|netpnb\.com|pnbindia\.in|chase\.com|citi\.com|sc\.com|dbs\.com|n26\.com|monzo\.com|wise\.com|cash\.app|cred\.club|payu\.in|(checkout|buy|js|dashboard|billing|invoice)\.stripe\.com|(pay|payments|wallet)\.google\.com|npci\.org\.in|groww\.in|angelone\.in|5paisa\.com|dhan\.co|indmoney\.com|smallcase\.com|schwab\.com|fidelity\.com|kraken\.com|crypto\.com|okx\.com|bybit\.com|coinswitch\.co|irs\.gov|(incometax|gst|uidai|epfindia|digilocker)\.gov\.in)$"#
    private static let moneyNames = #"(bank|(^|[.-])(onlinesbi|hdfc|icici|idfc|hsbc|barclays|santander|wellsfargo|capitalone|americanexpress|natwest|sparkasse|revolut|paypal|venmo|payoneer|skrill|klarna|razorpay|paytm|phonepe|mobikwik|freecharge|billdesk|ccavenue|cashfree|instamojo|juspay|zerodha|upstox|robinhood|etrade|interactivebrokers|coinbase|binance|coindcx|wazirx|metamask|trustwallet))"#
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
        let parts = URLComponents(string: address), host = (parts?.host ?? "").lowercased()
        if hit(moneySites, host) || hit(moneyNames, host) || hit(#"\b(net|internet|online|mobile)[ -]?banking\b"#, title) { return "it is about money, and that stays in the owner's hands" }
        if ["http", "https"].contains(parts?.scheme?.lowercased() ?? ""), hit(moneyPaths, parts?.path ?? "") { return "it is a payment page, and that stays in the owner's hands" }
        return nil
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

    /// `named` is the line written as a click, for the name checks in Step. `other` is the same for where a drag ends.
    public struct Parsed: Equatable, Sendable { public let command: Command, named: String, other: String }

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
    public static let push = 80.0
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
    public static let keys: [String: UInt16] = Keys.codes.filter { $0.key.count == 1 || ["left", "right", "up", "down", "space"].contains($0.key) }
}
