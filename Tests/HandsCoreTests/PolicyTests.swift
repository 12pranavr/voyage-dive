import Foundation
import Testing
@testable import HandsCore

@Test func reachPerApp() {
    for id in ["com.apple.Passwords", "com.1password.1password", "com.apple.SecurityAgent", "com.apple.UserNotificationCenter", "com.anthropic.claudefordesktop", "in.voyage.dive"] {
        if case .none = Policy.reach(id) {} else { Issue.record("\(id) must be off limits") }
    }
    if case .look = Policy.reach("") {} else { Issue.record("a program without a name must be look only") }
    for id in ["com.apple.Terminal", "com.microsoft.VSCode", "com.googlecode.iterm2", "com.openai.codex"] {
        if case .press = Policy.reach(id) {} else { Issue.record("\(id) must be press only") }
        #expect(Policy.stops(id, .look) == nil && Policy.stops(id, .press) == nil && Policy.stops(id, .full) != nil, "\(id)")
    }
    #expect(Policy.stops("", .look) == nil && Policy.stops("", .press) != nil)
    for need in [Need.look, .press, .full] { #expect(Policy.stops("com.apple.Passwords", need) != nil && Policy.stops("com.apple.Notes", need) == nil && Policy.stops("com.google.Chrome", need) == nil) }
    for id in ["net.whatsapp.WhatsApp", "com.apple.freeform", "com.apple.Notes", "com.spotify.client", "com.apple.finder", "com.apple.systempreferences", "com.apple.Safari", "com.google.Chrome", "org.mozilla.firefox", "company.thebrowser.Browser"] { #expect(Policy.reach(id) == .full, "\(id)") }
    #expect(Policy.alwaysAsks("com.apple.systempreferences") && !Policy.alwaysAsks("com.apple.Notes"))
}

@Test func onlyTheHandsAreOffLimits() {
    // The hands app shows the questions, so Claude may never click there. The stage only draws and runs the game window.
    for id in ["in.voyage.hands", "in.voyage.advance"] { if case .none = Policy.reach(id) {} else { Issue.record("\(id) must be off limits") } }
    #expect(Policy.reach("in.voyage.stage") == .full)
    #expect(Policy.unseen("com.1password.1password") && Policy.unseen("com.apple.Passwords") && Policy.unseen("com.apple.SecurityAgent") && !Policy.unseen("com.apple.Notes"))
}

@Test func commands() {
    #expect(Command.parse("click 5 \"Play\"")?.command == .step(.click(5)))
    #expect(Command.parse("double 5 \"Song\"")?.command == .double(5))
    #expect(Command.parse("double 5 \"Song\"")?.named == "click 5 \"Song\"")
    #expect(Command.parse("right 5 \"Song\"")?.command == .right(5))
    #expect(Command.parse("hover 5 \"Song\"")?.command == .hover(5))
    #expect(Command.parse("open Notes")?.command == .step(.open("Notes")))
    #expect(Command.parse("menu \"File\" \"Export…\"")?.command == .menu(["File", "Export…"]))
    #expect(Command.parse("drag 3 \"a.txt\" to 9 \"My \\\"old\\\" folder\"")?.other == "click 9 \"My \\\"old\\\" folder\"")
    #expect(Command.parse("tap 640 400.5 \"the red ball\"")?.command == .tap(640, 400.5, count: 1, right: false, "the red ball"))
    #expect(Command.parse("doubletap 6 4 \"clip\"")?.command == .tap(6, 4, count: 2, right: false, "clip"))
    #expect(Command.parse("swipe 1 2 30 40 \"slider\"")?.command == .swipe(1, 2, 30, 40, "slider"))
    #expect(Command.parse("place left")?.command == .place("left"))
    #expect(Command.parse("minimize all")?.command == .minimize(all: true))
    #expect(Command.parse("media louder")?.command == .media("louder"))
    #expect(Command.fieldName("type 5 \"To\" \"anna\"") == "\"To\"" && Command.fieldName("type 5 \"anna\"") == nil)
    for bad in ["", "run ls", "web google \"x\"", "see", "say \"hi\"", "ring 5", "menu \"File\"", "menu File Export", "drag 3 \"a\" 9 \"b\"", "tap 6 4", "tap x 4 \"a\"", "tap nan 4 \"a\"", "place away", "media eject", "double x", "click 5 \"open quote"] { #expect(Command.parse(bad) == nil, "\(bad)") }
}

@Test func dragsAskOnlyWhenSomethingCanBeLost() {
    for l in ["Bin", "Trash", "AirDrop", "Send"] { #expect(Safety.dropAsks(l), "\(l)") }
    for l in ["Documents", "Clip 12.mov", "Timeline", "Binder"] { #expect(!Safety.dropAsks(l), "\(l)") }
}

@Test func gamesGetOnlyPlayKeys() {
    for k in ["left", "right", "up", "down", "space", "w", "a", "s", "d", "1"] { #expect(Game.keys[k] != nil, "\(k)") }
    for k in ["escape", "return", "delete", "tab", "cmd", "ctrl", "option", "forwarddelete", "home"] { #expect(Game.keys[k] == nil, "\(k)") }
}

@Test func moneyAndSignInAsk() {
    for label in ["Send", "Delete", "Pay now", "Sell", "Swap", "Deposit", "Sign in", "Continue with Google", "Empty Trash"] {
        #expect(Safety.check(.click(1), target: Target(role: "button", label: label), focus: nil, bundle: "x") != .allow, "\(label)")
    }
    #expect(Safety.check(.click(1), target: Target(role: "button", label: "Liked Songs"), focus: nil, bundle: "x") == .allow)
}

@Test func aPushStopsButATremorDoesNot() {
    var hand = Takeover()
    let small = [hand.moved(3, 2, at: 1), hand.moved(2, 2, at: 1.2), hand.moved(5, 0, at: 5)]
    #expect(small == [false, false, false])
    var stopped = false
    for n in 0..<20 where !stopped { stopped = hand.moved(12, 4, at: 9 + Double(n) * 0.02) }
    #expect(stopped)
}

@Test func moneyAndPasswordPagesAreOnlyLookedAt() {
    for page in ["https://www.youtube.com/watch?v=abc", "https://en.wikipedia.org/wiki/Bank", "https://www.google.com/search?q=hdfc+netbanking", "https://mail.google.com/mail/u/0/#inbox", "https://www.amazon.in/dp/B0ABC",
                 "https://github.com/walidboulanouar/freefall", "https://web.whatsapp.com/", "http://localhost:4747/", "file:///Users/me/page.html", "about:blank", "chrome://newtab/", "https://www.apple.com/shop", "https://stripe.com/docs"] {
        #expect(Policy.handsOff(page) == nil, "\(page)"); #expect(!Policy.holdsSecrets(page), "\(page)")
    }
    for page in ["https://onlinesbi.sbi", "https://www.onlinesbi.sbi/personal", "https://retail.sbi.co.in/x", "https://netbanking.hdfcbank.com/netbanking/", "https://www.paypal.com/checkoutnow", "https://pay.google.com/", "https://www.coinbase.com/trade",
                 "https://zerodha.com", "https://kite.zerodha.com/orders", "https://checkout.stripe.com/c/pay/cs_1", "https://js.stripe.com/v3/elements-inner-card.html", "https://api.razorpay.com/v1/checkout/public", "https://www.amazon.in/gp/buy/spc/handlers/display.html",
                 "https://shop.example.com/checkout/", "https://wise.com/send", "https://web.phonepe.com", "https://eportal.incometax.gov.in/iec"] {
        #expect(Policy.handsOff(page) != nil, "\(page)"); #expect(!Policy.holdsSecrets(page), "\(page)")
    }
    #expect(Policy.handsOff("https://secure.example.co/login", title: "Net Banking - Example") != nil)
    for page in ["chrome://password-manager/passwords", "chrome://settings/payments", "about:logins", "https://passwords.google.com/", "https://vault.bitwarden.com/#/vault", "https://my.1password.com/"] {
        #expect(Policy.holdsSecrets(page) && Policy.handsOff(page) != nil, "\(page)")
    }
    // An extension can be a wallet or a password app. Its name in the title tells which must not even be read.
    #expect(Policy.handsOff("chrome-extension://abcdefgh/popup.html") != nil && !Policy.holdsSecrets("chrome-extension://abcdefgh/popup.html"))
    #expect(Policy.holdsSecrets("chrome-extension://abcdefgh/popup.html", title: "Bitwarden"))
}

private func pressed(_ role: String, _ label: String, _ bundle: String) -> Verdict { Safety.check(.click(1), target: Target(role: role, label: label), focus: nil, bundle: bundle) }

@Test func longLinksDoNotAskButButtonsDo() {
    let web = "com.google.Chrome"
    for title in ["How to sell a house in 10 days", "The best trade in cricket history, explained", "Why I will never order from them again"] { #expect(pressed("link", title, web) == .allow, "\(title)") }
    #expect(pressed("link", "Delete my account and everything in it", web) != .allow)
    #expect(pressed("link", "Sell", web) != .allow && pressed("button", "Send this message to all of them", web) != .allow)
    // Outside a browser a long link still asks.
    #expect(pressed("link", "How to sell a house in 10 days", "com.apple.mail") != .allow)
}

@Test func codeAppsAskBeforeAnythingThatRuns() {
    for label in ["Run", "Yes, proceed", "Allow always", "Continue", "Commit", "Push origin", "Apply changes", "OK"] { #expect(pressed("button", label, "com.openai.codex") != .allow, "\(label)") }
    for label in ["Email Refinement", "New chat", "Sidebar"] { #expect(pressed("button", label, "com.openai.codex") == .allow, "\(label)") }
}

@Test func codesAndCardsAreNeverTyped() {
    let web = "com.google.Chrome"
    func typed(_ text: String, into label: String, role: String = "field") -> Verdict { Safety.check(.type(nil, text), target: nil, focus: Target(role: role, label: label), bundle: web) }
    for label in ["Card number", "CVV", "OTP", "Enter the verification code", "UPI PIN", "One-time password", "Aadhaar number", "Account number"] { if case .deny = typed("1234", into: label) {} else { Issue.record("\(label) must be refused") } }
    if case .deny = typed("hunter2", into: "Password", role: "password") {} else { Issue.record("passwords must be refused") }
    for card in ["4242424242424242", "4242 4242 4242 4242", "my card is 5555-5555-5555-4444"] { if case .deny = typed(card, into: "Notes") {} else { Issue.record("\(card) must be refused") } }
    for fine in ["cute cats", "call me on 98765 43210", "order 4242424242424241 is late", "2026-12-24"] { #expect(typed(fine, into: "Search") == .allow, "\(fine)") }
}

@Test func keysAndMenusThatTouchThePage() {
    for keys in [["down"], ["pagedown"], ["cmd", "t"], ["cmd", "l"], ["escape"], ["cmd", "r"]] { #expect(Safety.harmless(keys, bundle: "com.google.Chrome"), "\(keys)") }
    for keys in [["return"], ["space"], ["cmd", "v"], ["cmd", "return"], ["a"], ["cmd", "w"]] { #expect(!Safety.harmless(keys, bundle: "com.google.Chrome"), "\(keys)") }
    #expect(!Safety.harmless(["cmd", "r"], bundle: "com.apple.dt.Xcode"))
    #expect(Safety.leaves(["cmd", "w"]) && !Safety.leaves(["cmd", "v"]) && !Safety.leaves(["return"]))
    #expect(Safety.fills("Edit Paste") && Safety.fills("Edit AutoFill Password") && !Safety.fills("File New Tab") && !Safety.fills("View Zoom In"))
}

@Test func replyButtonsPublishOnlyWithWordsInTheBox() {
    let reply = Target(role: "button", label: "Reply"), search = Target(role: "field", label: "Search"), box = Target(role: "field", label: "Add a comment")
    #expect(Safety.posts(reply) && !Safety.posts(Target(role: "button", label: "Comments 214")) && !Safety.posts(Target(role: "link", label: "Replying to a fan")))
    #expect(Safety.box(box) && !Safety.box(search))
    #expect(Safety.sendDetail([(search, "cats"), (box, "")].filter { Safety.box($0.0) }) == nil)
    #expect(Safety.sendDetail([(search, "cats"), (box, "great video")].filter { Safety.box($0.0) }) != nil)
}

/// What wipes something for good asks first, in a menu, on a button and in a long link. A filter button does not.
@Test func clearing() {
    func asks(_ role: String, _ label: String) -> Bool { if case .confirm = Safety.check(.click(1), target: Target(role: role, label: label), focus: nil, bundle: "com.google.Chrome") { true } else { false } }
    for l in ["Clear browsing data…", "Clear History…", "Clear all watch history", "Clear search history", "Clear cookies and cache", "Clear all"] { #expect(asks("button", l), "\(l)") }
    #expect(asks("link", "Clear the whole watch history of this account"))
    for l in ["Clear", "Clear filter", "Clear skies over Mumbai today"] { #expect(!asks("button", l), "\(l)") }
}
