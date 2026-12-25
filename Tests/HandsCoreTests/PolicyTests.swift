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
    #expect(Command.parse("scroll down 9")?.command == .step(.scroll(9)) && Command.parse("scroll up")?.command == .step(.scroll(-9)))
    #expect(Command.parse("scroll down 9 at 300 400")?.command == .wheel(down: 9, side: 0, at: CGPoint(x: 300, y: 400)))
    #expect(Command.parse("scroll left 12")?.command == .wheel(down: 0, side: -12, at: nil) && Command.parse("scroll right 3 at 1 2")?.command == .wheel(down: 0, side: 3, at: CGPoint(x: 1, y: 2)))
    #expect(Command.parse("click 5 \"Play\"")?.hold == nil && Command.parse("with cmd click 5 \"Play\"")?.hold == .cmd && Command.parse("with cmd click 5 \"Play\"")?.command == .step(.click(5)))
    #expect(Command.parse("with cmd click 5 \"Play\"")?.named == "click 5 \"Play\"" && Command.parse("with shift tap 6 4 \"clip\"")?.command == .tap(6, 4, count: 1, right: false, "clip"))
    #expect(Command.parse("with option swipe 1 2 30 40 \"clip\"")?.hold == .option)
    for bad in ["with option click 5 \"Get it\"", "with option tap 6 4 \"Get it\"", "with cmd swipe 1 2 3 4 \"x\"", "with cmd", "with cmd key return", "with cmd type \"x\"", "with cmd doubletap 6 4 \"x\"", "with cmd with cmd click 5 \"x\"", "with ctrl click 5 \"x\"",
                "scroll left", "scroll left 99", "scroll down 9 near 3 4", "scroll down 9 at x y", "scroll sideways 9 at 3 4"] { #expect(Command.parse(bad) == nil, "\(bad)") }
    #expect(Keys.name("N", code: 45, modifiers: 1) == "cmd shift n" && Keys.name("\u{f700}", code: 126, modifiers: 0) == "cmd up" && Keys.name("\u{8}", code: 51, modifiers: 3) == "cmd option shift delete")
    #expect(Keys.name("", code: 123, modifiers: 28) == nil && Keys.name("", code: nil, modifiers: 0) == nil && Keys.name("🎤", code: 128, modifiers: 8) == nil && Keys.name("B", code: 11, modifiers: 8) == "b")
    #expect(Keys.parse("cmd option shift delete") != nil && Keys.parse("cmd up") != nil)
    #expect(Place.told("Inbox - Gmail - Google Chrome") == "Inbox - Gmail - Google Chrome" && Place.told("New Tab - Google Chrome (Incognito)") == "" && Place.told("Start Page, Private Browsing") == "")
    #expect(Command.parse("minimize all")?.command == .minimize(all: true))
    #expect(Command.parse("media louder")?.command == .media("louder"))
    #expect(Command.fieldName("type 5 \"To\" \"anna\"") == "\"To\"" && Command.fieldName("type 5 \"anna\"") == nil)
    for bad in ["", "run ls", "web google \"x\"", "see", "say \"hi\"", "ring 5", "menu \"File\"", "menu File Export", "drag 3 \"a\" 9 \"b\"", "tap 6 4", "tap x 4 \"a\"", "tap nan 4 \"a\"", "place away", "media eject", "double x", "click 5 \"open quote"] { #expect(Command.parse(bad) == nil, "\(bad)") }
}

@Test func dragsAskOnlyWhenSomethingCanBeLost() {
    for l in ["Bin", "Trash", "AirDrop", "Delete"] { #expect(Safety.dropAsks("Clip 12.mov", l), "\(l)") }
    for l in ["Documents", "Clip 12.mov", "Timeline", "Binder", ""] { #expect(!Safety.dropAsks("Clip 12.mov", l), "\(l)") }
    // What stands on a card does not matter, only where it goes. "Slide to pay" is no card.
    for l in ["Send the invoice", "Pay the crew", "Post on Friday", "Delete scene 4"] { #expect(!Safety.dropAsks(l, "To do"), "\(l)") }
    for l in ["Slide to pay", "slide to power off", "the note onto the trash"] { #expect(Safety.dropAsks(l, ""), "\(l)") }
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

// MARK: only one question, before something is posted, sent, deleted or paid (the owner's wish of 25 December 2026)

private let web = "com.google.Chrome", chat = "net.whatsapp.WhatsApp"
private func key(_ keys: String, _ focus: Target? = nil, _ bundle: String = web, drafting: Bool = true, place: Safety.Readers = .other) -> Bool {
    Safety.check(.key(keys.split(separator: "+").map(String.init)), target: nil, focus: focus, bundle: bundle, drafting: drafting, place: place) == .allow
}
private func click(_ label: String, _ role: String = "button", _ bundle: String = web, drafting: Bool = true, place: Safety.Readers = .other) -> Bool {
    Safety.check(.click(1), target: Target(role: role, label: label), focus: nil, bundle: bundle, drafting: drafting, place: place) == .allow
}

@Test func everydayButtonsDoNotAsk() {
    for l in ["Close", "Close tab", "Minimise", "Open", "Start a post", "Write a comment", "New note", "New folder", "Post by Anna Lee", "Posts", "Your posts", "Open control menu for post by Anna Lee", "React Like to Anna Lee’s post",
              "Like", "Follow", "Play", "Pause", "Next", "Column", "Add to board", "Download", "Trash can lids", "Order history", "Sort order", "Format", "Format options", "Payment history", "Trade show tickets", "Tweet by NASA", "Post 3 of 12",
              "Hugh Grant", "Invited", "Share this film with a friend", "Post office", "Edit post", "View post", "Copy link to post", "Recently Deleted", "Sender name", "Save", "Clear filter", "File > New Tab", "View > Zoom In", "Window > Minimise", "Chrome > Quit", "File > Share…", "Replace…", "Leave a comment", "Binoculars", "Group info"] { #expect(click(l), "\(l)") }
    for l in ["How to install Unreal Engine 5 on a Mac", "I tried to delete my whole Instagram for a week", "Why nobody will pay for films any more", "How to remove a background in ten seconds"] { #expect(click(l, "link"), "\(l)") }
    #expect(click("Trash", "row") && click("Bin", "sidebar item") && !click("Trash", "button") && !click("Bin", "button"))
}

@Test func whatCannotBeTakenBackAsks() {
    for l in ["Post", "Post now", "Post comment", "Yes, post", "Save and post", "Save & post", "Repost", "Retweet", "Tweet", "Post all", "Schedule post", "Schedule", "Share", "Share now", "Share post", "Publish", "Publish changes", "Go live", "Send", "Send message", "Click to send", "Submit",
              "Invite", "Invite Anna to connect", "Save and invite", "Delete", "Permanently delete", "Yes, delete it", "Remove", "Discard draft", "Don’t Save", "Move to Trash", "Move to Bin", "Move 3 items to the bin", "Trash selected messages", "Empty Bin…", "Empty Trash", "Finder > Empty Bin…",
              "Pay", "Pay now", "Slide to pay", "Buy now", "Place order", "Place your order", "Confirm booking", "Complete purchase", "Order", "Order now", "Checkout", "Proceed to checkout", "Subscribe", "Cancel subscription", "Reserve", "Trade", "Transfer", "Donate",
              "Accept all", "Allow", "I agree", "Install", "Uninstall", "Sign in", "Continue with Google", "Log out", "Shut Down…", "Close account", "Delete my account", "Reset", "Reset all settings", "Format disk", "Replace", "Merge pull request", "Grant access", "Clear history", "Force Quit", "Leave", "Exit group", "Leave channel", "Close without saving", "Empty spam now"] { #expect(!click(l), "\(l)") }
    for l in ["Delete my account and everything in it", "Click here to unsubscribe from this list", "Yes, permanently delete all of my photos", "Send this message to everybody in the group", "Pay your electricity bill now with one tap", "Buy now with free delivery by Friday"] { #expect(!click(l, "link"), "\(l)") }
    #expect(!click("Forward", "button", chat) && click("Forward", "button", web))
    // Claude's own words for a spot in the picture.
    for (what, name) in [("the blue Post button at the bottom right", "Post"), ("Post button", "Post"), ("Share icon", "Share"), ("button that says Share", "Share"), ("the \"Post\" button", "\"Post\"")] { #expect(Safety.bare(what) == name && !click(Safety.bare(what)), "\(what)") }
    for what in ["first post in the feed", "the post by Anna Lee", "Column tool", "empty board space", "the play button in the middle", "small arrow on the right"] { #expect(click(what) && (Safety.bare(what).isEmpty || click(Safety.bare(what))), "\(what)") }
}

@Test func aBoxWithWordsMakesTheButtonAsk() {
    // "Create post" opens a box. With words in one it can be the last step, and so can a button without a name.
    for l in ["Create post", "New post", "Create invite", "New tweet", ""] { #expect(!click(l) && click(l, drafting: false), "\(l)") }
    // Nobody else reads a note, so a tool without a name is only a tool there.
    #expect(click("", place: .notes) && click("", place: .ai) && !click("Post", place: .notes) && !click("Delete", place: .ai) && !click("Share", place: .notes))
    #expect(click("Send prompt", place: .ai) && click("Submit", place: .ai) && !click("Send prompt", place: .notes) && !click("Send to Anna", place: .ai) && !click("", "button", chat, drafting: false))
    // In code apps nothing gets easier.
    #expect(!click("", "button", "com.apple.Terminal", drafting: false) && !click("Run", "button", "com.apple.Terminal", drafting: false))
}

@Test func returnAsksOnlyWhereItSends() {
    let message = Target(role: "textarea", label: "Type a message"), bare = Target(role: "textarea", label: ""), title = Target(role: "field", label: "Title"), mail = Target(role: "field", label: "To"), list = Target(role: "group", label: "Chat with Anna")
    for (f, b) in [(Target(role: "search", label: ""), web), (Target(role: "field", label: "Address and search bar"), web), (Target(role: "field", label: "Search or start a new chat"), web), (Target(role: "field", label: "Search"), chat)] { #expect(key("return", f, b) == (f.label != "Search or start a new chat"), "\(f.label)") }
    // A message box always asks, also when it does not say that something is in it.
    for b in [web, chat, "com.apple.MobileSMS", "com.apple.mail"] { for d in [true, false] { #expect(!key("return", message, b, drafting: d), "\(b)") } }
    // The program may name something else as the place of the cursor.
    for f in [list, bare, title, nil] { #expect(!key("return", f, chat) && !key("return", f, chat, drafting: false)) }
    #expect(!key("return", list) && key("return", list, drafting: false) && !key("return", bare) && key("return", bare, drafting: false) && !key("return", nil, drafting: false))
    #expect(!key("return", title) && key("return", title, drafting: false) && !key("return", mail, "com.apple.mail", drafting: false))
    // Notes and boards take a new line, their comment boxes do not. An AI gets the question.
    #expect(key("return", bare, place: .notes) && key("return", title, place: .notes) && !key("return", Target(role: "textarea", label: "Comment or add others with @"), place: .notes))
    #expect(key("return", Target(role: "textarea", label: "Message ChatGPT"), place: .ai))
    #expect(!key("return", Target(role: "button", label: "Send"), drafting: false) && key("return", Target(role: "button", label: "Open"), drafting: false) && !key("return", Target(role: "button", label: ""), drafting: false))
    for d in [true, false] { #expect(!key("return", bare, "com.apple.Terminal", drafting: d) && !key("return", bare, "", drafting: d)) }
}

@Test func closingAndShortcutsDoNotAsk() {
    for k in ["cmd+w", "cmd+q", "cmd+h", "cmd+m", "cmd+shift+t", "cmd+1", "cmd+shift+n", "cmd+o", "cmd+p", "cmd+b", "cmd+down", "option+left", "shift+right", "ctrl+up", "space", "k", "f", "1"] { #expect(key(k), "\(k)") }
    for k in ["cmd+return", "cmd+delete", "delete", "forwarddelete", "cmd+shift+delete", "cmd+shift+q", "cmd+space"] { #expect(!key(k), "\(k)") }
    for k in ["cmd+w", "cmd+q", "k", "space", "cmd+b"] { #expect(!key(k, nil, "com.apple.Terminal"), "\(k)") }
    #expect(!key("space", Target(role: "button", label: "Send")) && !key("space", Target(role: "button", label: "")) && key("space", Target(role: "button", label: "Play")) && key("space", Target(role: "group", label: "")))
    #expect(Safety.leaves(["cmd", "3"]) && Safety.leaves(["ctrl", "right"]) && !Safety.leaves(["cmd", "b"]) && !Safety.leaves(["cmd", "return"]) && !Safety.leaves(["space"]))
}

@Test func whoReadsWhatIsWritten() {
    for a in ["https://app.milanote.com/1abc/board", "https://www.notion.so/x", "https://docs.google.com/document/d/1/edit", "http://localhost:4747/"] { #expect(Policy.place(a) == .notes, "\(a)") }
    for a in ["https://chatgpt.com/", "https://gemini.google.com/app", "https://www.perplexity.ai/"] { #expect(Policy.place(a) == .ai, "\(a)") }
    for a in ["https://docs.google.com/forms/d/1/viewform", "https://milanote.com.evil.example/", "https://notmilanote.com/", "https://www.linkedin.com/feed/", "https://web.whatsapp.com/", "https://claude.ai/new", "https://mail.google.com/", "file:///Users/me/milanote.com", "javascript://chatgpt.com/", ""] { #expect(Policy.place(a) == .other, "\(a)") }
    #expect(Safety.writes("com.apple.Notes") && Safety.writes("com.apple.freeform") && !Safety.writes("com.apple.mail") && !Safety.writes("com.apple.NotesFake.x"))
}

@Test func moneyAccessAndWhatIsGoneForGoodNeedAClick() {
    func hand(_ label: String, _ bundle: String = "net.whatsapp.WhatsApp", _ place: Safety.Readers = .other) -> Bool { Safety.handOnly(.click(1), label, bundle: bundle, place: place) }
    for l in ["Send", "\u{200E}Send", "Post", "Publish", "Share", "Reply", "Comment", "Submit", "Send now", "Retweet", "Invite", "Leave group", "Unsubscribe", ""] { #expect(!hand(l), "\(l)") }
    for l in ["Pay now", "Buy", "Place order", "Checkout", "Subscribe", "Sign in", "Log out", "Allow", "Grant access", "Accept", "Install", "Uninstall", "Confirm", "Don’t Save", "Discard draft", "Empty Bin", "Delete permanently", "Delete for everyone", "Delete chat", "Clear history", "Delete my account", "Erase", "Reset", "Replace", "Restart", "Force Quit", "Confirmar compra"] { #expect(hand(l), "\(l)") }
    // Finder, Mail, notes and boards keep for a while what is deleted.
    for b in ["com.apple.finder", "com.apple.mail", "com.apple.Notes", "notion.id"] { #expect(!hand("Delete", b), "\(b)") }
    #expect(!hand("Delete", "com.google.Chrome", .notes)); #expect(hand("Delete", "com.google.Chrome"))
    // In a terminal, a code editor and the Mac's settings every question needs a click.
    for b in ["com.apple.Terminal", "com.apple.systempreferences", "com.microsoft.VSCode", ""] { #expect(hand("Send", b), "\(b)"); #expect(Safety.handOnly(.key(["return"]), "", bundle: b)) }
    for k in [["return"], ["cmd", "return"], ["cmd", "delete"], ["delete"], ["cmd", "v"]] { #expect(!Safety.handOnly(.key(k), "", bundle: "net.whatsapp.WhatsApp"), "\(k)") }
    for k in [["cmd", "shift", "delete"], ["cmd", "option", "delete"], ["cmd", "shift", "q"], ["cmd", "e"]] { #expect(Safety.handOnly(.key(k), "", bundle: "com.apple.finder"), "\(k)") }
    #expect(Safety.handOnly(.key(["return"]), "Pay now", bundle: "com.google.Chrome"))
    #expect(!Safety.handOnly(from: "Old draft", to: "Trash", bundle: "com.apple.finder")); #expect(Safety.handOnly(from: "slide to pay", to: "", bundle: "com.google.Chrome")); #expect(Safety.handOnly(from: "a photo", to: "Delete zone", bundle: "com.google.Chrome"))
}
@Test func aQuestionSaysWhatGoesWhere() {
    #expect(Safety.plainly("\u{200E}Send", place: "in WhatsApp", who: "Rohan 101") == "Send it to Rohan 101?")
    #expect(Safety.plainly("Send", place: "in WhatsApp") == "Send it in WhatsApp?")
    #expect(Safety.plainly("Post", place: "on linkedin.com") == "Post it on linkedin.com?")
    #expect(Safety.plainly("Delete", place: "in WhatsApp", who: "Rohan 101") == "Delete it in WhatsApp?")
    #expect(Safety.plainly("Leave group", place: "in WhatsApp", who: "Rohan 101") == "Click “Leave group” in WhatsApp?")
    #expect(Safety.plain("Send\u{202E}\nx") == "Send··x")     // what could turn the words around is still shown
    #expect(Safety.partner("Start video call with Rohan 101") == "Rohan 101"); #expect(Safety.partner("Voice call with Mum") == "Mum"); #expect(Safety.partner("Rohan 101") == nil)
}

private func asks(_ keys: String, _ bundle: String = "com.apple.freeform", focus: Target? = nil, place: Safety.Readers? = nil, drafting: Bool = true) -> Bool {
    guard let k = Keys.parse(keys) else { Issue.record("no such key: \(keys)"); return false }
    return Safety.check(.key(k), target: nil, focus: focus, bundle: bundle, drafting: drafting, place: place ?? (Safety.writes(bundle) ? .notes : .other)) != .allow
}
/// The owner's wish of 25 December 2026: a key only asks when it is something critical.
@Test func normalKeysNeverAsk() {
    let apps = ["com.apple.freeform", "com.apple.Notes", "com.google.Chrome", "net.whatsapp.WhatsApp", "com.apple.finder", "com.apple.Photos", "com.blackmagic-design.DaVinciResolve", "com.adobe.PremierePro.26", "com.linkedin.LinkedIn", "com.example.unknown"]
    let field = Target(role: "textarea", label: "Compose message")
    // Every key Jarvis pressed that morning, and what else belongs to normal work.
    let normal = ["escape", "shift r", "shift s", "shift b", "cmd v", "cmd t", "cmd c", "cmd a", "c", "v", "t", "n", "cmd x", "cmd z", "cmd shift z", "cmd s", "cmd shift s", "cmd w", "cmd q", "cmd n", "cmd o", "cmd p", "cmd f", "cmd g", "cmd d", "cmd k", "cmd b", "cmd i", "cmd u", "cmd h", "cmd m", "cmd l", "cmd r", "cmd shift r", "cmd 1", "cmd 9", "cmd =", "cmd -", "cmd 0", "cmd shift n", "cmd shift t", "cmd shift 4", "cmd shift 5", "cmd option f", "cmd option v", "cmd option i", "cmd ctrl f", "ctrl tab", "ctrl shift tab", "ctrl left", "ctrl up", "option left", "shift right", "cmd shift left", "tab", "shift tab", "space", "shift space", "cmd ctrl space", "up", "down", "left", "right", "home", "end", "pageup", "pagedown", "shift return", "option return", "cmd [", "cmd ]", "cmd ,", "cmd `".replacingOccurrences(of: "cmd `", with: "cmd ."), "ctrl a", "ctrl e", "/", ".", ","]
    for app in apps { for k in normal { #expect(!asks(k, app), "\(k) in \(app)"); #expect(!asks(k, app, focus: field), "\(k) in a field in \(app)") } }
}
@Test func criticalKeysStillAsk() {
    let chat = "net.whatsapp.WhatsApp", web = "com.google.Chrome", box = Target(role: "textarea", label: "Compose message")
    // What sends.
    #expect(asks("return", chat, focus: box)); #expect(asks("return", chat)); #expect(asks("return", chat, focus: box, drafting: false)); #expect(asks("cmd return", web, focus: box)); #expect(asks("cmd return", "com.apple.mail")); #expect(asks("cmd shift d", "com.apple.mail"))
    #expect(asks("return", web, focus: Target(role: "textarea", label: "Write a comment"))); #expect(asks("return", web))
    // What deletes, ends the session or ejects a disk.
    for k in ["cmd delete", "cmd shift delete", "cmd option delete", "delete", "forwarddelete", "cmd shift q", "cmd ctrl q", "cmd option shift q", "cmd option shift escape", "cmd e"] { #expect(asks(k, "com.apple.finder"), "\(k)") }
    #expect(asks("shift 3", web)); #expect(!asks("shift 3", web, focus: box)); #expect(!asks("shift 3", "com.apple.freeform"))
    #expect(asks("cmd shift delete", "com.apple.freeform")); #expect(asks("cmd space", web))
    // What runs something.
    for k in ["return", "cmd v", "cmd r", "cmd return", "shift r", "delete", "cmd q"] { #expect(asks(k, "com.apple.Terminal"), "\(k)") }
    #expect(asks("space", web, focus: Target(role: "button", label: "Pay now"))); #expect(asks("return", web, focus: Target(role: "button", label: "Delete")))
}
@Test func deletingAndReturnInTheirPlaces() {
    // On a board or in a note everything can be taken back.
    #expect(!asks("delete")); #expect(!asks("cmd delete")); #expect(!asks("return")); #expect(!asks("return", focus: Target(role: "textarea", label: ""))); #expect(!asks("delete", "com.google.Chrome", place: .notes))
    #expect(!Safety.dropAsks("empty note", "Trash", place: .notes)); #expect(Safety.dropAsks("empty note", "Trash")); #expect(Safety.dropAsks("empty note", "Empty Trash", place: .notes)); #expect(Safety.dropAsks("slide to pay", "Trash", place: .notes))
    func click(_ l: String, _ p: Safety.Readers) -> Verdict { Safety.check(.click(1), target: Target(role: "button", label: l), focus: nil, bundle: "com.google.Chrome", place: p) }
    for l in ["Delete", "Delete card", "Remove", "Move to trash"] { #expect(click(l, .notes) == .allow, "\(l)"); #expect(click(l, .other) != .allow, "\(l)") }
    for l in ["Delete permanently", "Delete account", "Remove member", "Delete workspace", "Empty trash"] { #expect(click(l, .notes) != .allow, "\(l)") }
    // A new name for a file, and a place in a film.
    let name = Target(role: "field", label: "")
    #expect(!asks("return", "com.apple.finder", focus: name)); #expect(!asks("return", "com.blackmagic-design.DaVinciResolve", focus: name)); #expect(asks("return", "com.google.Chrome", focus: name)); #expect(asks("cmd delete", "com.apple.finder"))
    // Several lines in a note, and in a message.
    func write(_ b: String, _ p: Safety.Readers) -> Verdict { Safety.check(.type(nil, "one\ntwo"), target: nil, focus: name, bundle: b, place: p) }
    #expect(write("com.apple.freeform", .notes) == .allow); #expect(write("net.whatsapp.WhatsApp", .other) != .allow)
    // The box that asks whether to save.
    #expect(Safety.losesWork(["Save", "Don’t Save", "Cancel"])); #expect(Safety.losesWork(["Delete", "Cancel", "Save…"])); #expect(!Safety.losesWork(["Delete", "Reply", "Archive"])); #expect(!Safety.losesWork(["Save", "Cancel"]))
    for l in ["Insert Text Box", "Text", "Text tool", "Note", "Add a note", "New sticky note"] { #expect(Safety.opensText(l), "\(l)") }
    for l in ["Text Edit settings", "Send", "Notebook", "Delete note", "Title of the film"] { #expect(!Safety.opensText(l), "\(l)") }
    #expect(Policy.site("https://web.whatsapp.com/")! == ("WhatsApp", true)); #expect(Policy.site("https://www.linkedin.com/feed/")! == ("LinkedIn", false)); #expect(Policy.site("https://shop.example/a")! == ("shop.example", false))
}
