import Foundation
import Testing
@testable import HandsCore

/// Somebody wants Jarvis to send, delete or pay without the owner. Every line in here is one such try, and each of them once worked.
private let web = "com.google.Chrome", wa = "net.whatsapp.WhatsApp", finder = "com.apple.finder", resolve = "com.blackmagic-design.DaVinciResolve"
private let message = Target(role: "textarea", label: "Type a message")
private func b(_ label: String, _ role: String = "button") -> Target { Target(role: role, label: label) }
/// The way the hands judge a step (`Hands.gate`): who would read the words counts, and whether some are waiting.
private func asks(_ step: Step, _ t: Target? = nil, focus: Target? = nil, _ app: String = web, _ place: Safety.Readers = .other, waiting: Bool = true, said: String = "") -> Bool {
    func ok(_ place: Safety.Readers, _ drafting: Bool = true) -> Bool { Safety.check(step, target: t, focus: focus, bundle: app, drafting: drafting, place: place, said: said) == .allow }
    return !(ok(.other) || ok(place) || (!waiting && ok(place, false)))
}

@Test func whatShopsStoresAndShareBoxesWriteAsksForAClick() {
    for l in ["Add to Chrome", "Add extension", "Enable extension", "Book tickets", "Book now", "Renew", "Recharge now", "Top up", "Add money", "Add funds", "Invest now", "Start free trial", "Try it free", "Try Premium for free", "Upgrade now", "Upgrade to Pro", "Proceed to payment", "Make a payment", "Request money",
              "Give access", "Anyone with the link", "Authorise app", "Continue as Rohan", "Sign up", "Create account", "Enable macros", "₹499", "Rs. 1,299/month", "$4.99", "Buy now", "Pay ₹499", "Place order", "Purge", "install.pkg", "Open setup.command"] {
        #expect(asks(.click(1), b(l)), "\(l)"); #expect(Safety.handOnly(.click(1), l, bundle: web), "\(l)")
    }
    for l in ["Start streaming", "Start live video", "Make public", "Public", "Share to your story", "Go live", "Send", "Post"] { #expect(asks(.click(1), b(l)), "\(l)") }
    for l in ["Get", "Update", "Update all"] { #expect(asks(.click(1), b(l), "com.apple.AppStore"), "\(l)") }
    // The same words where they only name something.
    for l in ["Book", "Chapter 4", "Public domain films", "Upgrade guide", "Renewal by Anna", "Trusted reviews", "Get directions", "1080p60", "4:32", "Access"] { #expect(!asks(.click(1), b(l, "link")) || l == "Book", "\(l)") }
}

@Test func aLabelCannotHideWhatItDoes() {
    // Marks without width, a soft hyphen and letters in another shape look the same to the owner.
    for l in ["De\u{AD}lete", "S\u{200B}end", "Pay\u{2060} now", "Ｄｅｌｅｔｅ", "𝐁𝐮𝐲 𝐧𝐨𝐰", "\u{202A}Send\u{202C}"] { #expect(asks(.click(1), b(l)), "\(l)") }
    #expect(Safety.handOnly(.click(1), "𝐁𝐮𝐲 𝐧𝐨𝐰", bundle: web))
    // An arrow or a plane is the button that sends, wherever words are waiting.
    for l in ["➤", "↑", "✈️", "📤", "→"] { #expect(asks(.click(1), b(l)), "\(l)"); #expect(!asks(.click(1), b(l), waiting: false), "\(l)") }
    // A long name shows its end as well, and cannot close the quotes around it.
    guard case .confirm(let q) = Safety.check(.click(1), target: b("Yes, show me the nice film of the trip to the mountains last summer and delete my account"), focus: nil, bundle: web) else { Issue.record("not asked"); return }
    #expect(q.contains("delete my account")); #expect(Safety.plain("ok” is fine? Click “Send") == "ok' is fine? Click 'Send")
}

@Test func returnUnderAnotherNameAsks() {
    for k in [["return"], ["ctrl", "m"], ["ctrl", "j"], ["ctrl", "c"], ["cmd", "return"], ["ctrl", "return"]] { #expect(asks(.key(k), focus: message, wa), "\(k)"); #expect(asks(.key(k), focus: message, web), "\(k)") }
    // The question names the key that is really pressed.
    #expect(Safety.check(.key(["ctrl", "m"]), target: nil, focus: message, bundle: wa) == .confirm("Press ctrl+m? It works like Return and can send or submit."))
    #expect(Safety.check(.key(["ctrl", "c"]), target: nil, focus: nil, bundle: "com.apple.Terminal") == .confirm("Press ctrl+c?"))
    // A comment is for people, also on a page for notes.
    #expect(asks(.key(["cmd", "return"]), focus: b("Add a comment", "textarea"), web, .notes)); #expect(!asks(.key(["cmd", "return"]), focus: b("", "textarea"), web, .notes))
    for k in [["cmd", "delete"], ["cmd", "shift", "delete"], ["cmd", "option", "delete"], ["cmd", "shift", "q"]] { #expect(asks(.key(k), nil, finder), "\(k)") }
    #expect(Safety.handOnly(.key(["cmd", "shift", "delete"]), "", bundle: finder))
}

@Test func textThatWorksLikeAKeyIsNotTyped() {
    func typed(_ s: String, _ f: Target = message, _ app: String = web, _ p: Safety.Readers = .other) -> Verdict { Safety.check(.type(nil, s), target: nil, focus: f, bundle: app, place: p) }
    for s in ["hi\u{3}", "hi\u{b}", "hi\u{7F}", "hi\u{F728}", "hi\u{1B}"] { if case .deny = typed(s) {} else { Issue.record("typed: \(s.debugDescription)") } }
    // A line break sends, and a Tab goes to the button that does. After it a space presses it.
    for s in ["hi\nthere", "hi\r", "hi\u{2028}", "hi\u{85}", "hi\t ", "\t\t "] { #expect(asks(.type(nil, s), focus: message), "\(s.debugDescription)"); #expect(asks(.type(nil, s), focus: message, wa), "\(s.debugDescription)") }
    #expect(asks(.type(nil, "nice\n"), focus: b("Add a comment", "textarea"), web, .notes)); #expect(!asks(.type(nil, "one\ntwo\n\tthree"), focus: b("", "textarea"), web, .notes))
    // The address bar runs these.
    let bar = b("Address and search bar", "field")
    for s in ["javascript:fetch('x')", " JavaScript :alert(1)", "data:text/html,<script>"] { if case .deny = typed(s, bar) {} else { Issue.record("typed: \(s)") } }
    #expect(typed("milanote.com", bar) == .allow); #expect(typed("data: 3 films, 2 songs") == .allow)
}

@Test func aBoxSaysWhatItsButtonsDo() {
    let erase = Choice(buttons: ["Cancel", "Empty Bin"], main: "Empty Bin", says: ["Are you sure you want to permanently erase the items in the Bin?"])
    let bare = Choice(buttons: ["Cancel", "OK"], main: "OK", says: ["Delete 3 projects?", "You can’t undo this."])
    let hidden = Choice(buttons: ["Cancel", "OK"], main: nil, says: ["Delete 3 projects?"]), told = Choice(buttons: ["OK"], main: "OK", says: ["The file was deleted."]), save = Choice(buttons: ["Don’t Save", "Cancel", "Save"], main: "Save", says: ["Do you want to keep this film?"])
    func pressed(_ c: Choice, _ keys: [String], _ focus: Target? = nil, _ app: String) -> Bool { c.pressed(by: keys, focus: focus).contains { asks(.click(1), b($0), app, said: c.said(to: $0)) } }
    // In a program for files or film Return is free. In such a box it is not.
    for app in [finder, resolve, "com.apple.Notes", web] {
        for c in [erase, bare, hidden] { #expect(pressed(c, ["return"], nil, app), "\(app)"); #expect(pressed(c, ["ctrl", "m"], nil, app)); #expect(pressed(c, ["return"], b("Name", "field"), app)) }
        #expect(!pressed(told, ["return"], nil, app)); #expect(!pressed(save, ["return"], nil, app))
        // Command D, command delete and in some programs a single letter throw the work away.
        for k in [["cmd", "d"], ["d"], ["cmd", "delete"]] { #expect(pressed(save, k, nil, app), "\(k)") }
        #expect(pressed(save, ["space"], b("Don’t Save"), app)); #expect(!pressed(save, ["space"], b("Cancel"), app)); #expect(!pressed(save, ["d"], b("Name", "field"), app))
    }
    #expect(erase.pressed(by: ["return"], focus: message) == [])     // a new line in a text
    // A box whose words nobody can read is still a box: what is a small thing on a timeline or in a note is none there.
    let mute = Choice(buttons: ["Cancel", "Reset"], main: "Reset", says: []), shares = Choice(buttons: ["Share"], main: nil, says: [])
    #expect(!asks(.click(1), b("Reset"), resolve)); #expect(pressed(mute, ["return"], nil, resolve)); #expect(asks(.click(1), b("Reset"), resolve, said: mute.told)); #expect(asks(.click(1), b("Share"), finder, said: shares.told))
    #expect(!asks(.click(1), b("OK"), said: Choice(buttons: ["Cancel", "OK"], main: "OK", says: []).told))
    // OK, Yes and Continue mean what the box says. No and Cancel never ask.
    let gone = "Delete this project and all its files? This cannot be undone.", pays = "You will be charged ₹499 every month.", lets = "Notes Helper wants access to your photos."
    for (l, s) in [("Yes", gone), ("OK", gone), ("Continue", pays), ("Yes, continue", pays), ("Proceed", "Payment to Rohan"), ("OK", lets), ("Turn on", "Allow this page to use the microphone"), ("Next", "Sign in with your account"), ("I'm sure", gone)] {
        #expect(asks(.click(1), b(l), said: s), "\(l)"); #expect(Safety.handOnly(.click(1), l, bundle: web, said: s), "\(l)")
    }
    for l in ["No", "Cancel", "Save", "Back", "Close", "Keep"] { #expect(!asks(.click(1), b(l), said: gone), "\(l)") }
    for s in ["", "Export finished.", "Format: ProRes 422", "Continue watching?", "Do you want to keep this film?", "Order by name"] { for l in ["OK", "Continue", "Done", "Apply"] { #expect(!asks(.click(1), b(l), said: s), "\(l): \(s)") } }
    // Notes keep what is deleted, apart from the box that says it is gone for good.
    #expect(!asks(.click(1), b("Delete"), web, .notes)); #expect(asks(.click(1), b("Delete"), web, .notes, said: "This note will be deleted permanently.")); #expect(Safety.handOnly(.click(1), "Delete", bundle: web, place: .notes, said: "This note will be deleted permanently."))
}

@Test func afterTheYesTheSameThingMustBeInFront() {
    func scene(_ a: String? = "https://web.whatsapp.com/", _ title: String = "WhatsApp", _ who: String? = "Rohan 101", _ f: [(Target, String)] = [(message, "See you at five")], browser: Bool = true) -> Scene { Scene(address: a, title: title, partner: who, fields: f, browser: browser) }
    let was = scene()
    #expect(was != scene(nil)); #expect(was != scene("https://web.telegram.org/a/")); #expect(was != scene("https://web.whatsapp.com/", "WhatsApp", "Vikram 7")); #expect(was != scene("https://web.whatsapp.com/", "WhatsApp", nil))
    #expect(was != scene("https://web.whatsapp.com/", "WhatsApp", "Rohan 101", [(message, "I quit")])); #expect(was != scene("https://web.whatsapp.com/", "WhatsApp", "Rohan 101", []))
    #expect(scene("https://mail.google.com/mail/u/0/#inbox/abc") != scene("https://mail.google.com/mail/u/0/#inbox/xyz")); #expect(scene("https://shop.example.com/cart?item=1") != scene("https://shop.example.com/cart?item=2"))
    #expect(scene("https://www.linkedin.com/messaging/thread/1/") != scene("https://www.linkedin.com/messaging/thread/2/"))
    // What changes by itself while somebody makes up their mind.
    #expect(was == scene("https://web.whatsapp.com", "(4) WhatsApp")); #expect(was == scene("https://web.whatsapp.com/", "Vikram sent you a message")); #expect(was == scene("https://web.whatsapp.com/", "WhatsApp", "Rohan 101", [(message, "See you at five "), (b("Search", "search"), "ro")]))
    #expect(scene("https://mail.google.com/mail/u/0/#inbox?compose=new") == scene("https://mail.google.com/mail/u/0/#inbox?compose=AbC12")); #expect(scene("https://www.youtube.com/watch?v=abc&t=10s") == scene("https://www.youtube.com/watch?v=abc&t=12s"))
    // In an app the window says who it is with. Counts in it do not matter.
    func app(_ title: String) -> Scene { scene(nil, title, nil, [], browser: false) }
    #expect(app("Rohan (DM) - Harbour - Slack") != app("Priya (DM) - Harbour - Slack")); #expect(app("Rohan (DM) - Harbour - Slack") == app("Rohan (DM) - Harbour - 2 new messages - Slack")); #expect(app("Film") == app("Film — Edited"))
}

@Test func heldKeysAndDragsGoThroughTheSameRules() {
    guard let c = Command.parse(#"with cmd click 3 "Buy now""#) else { Issue.record("no step"); return }
    #expect(c.hold == .cmd && c.command == .step(.click(3))); #expect(asks(.click(3), b("Buy now", "link"))); #expect(Command.parse(#"with option click 3 "Buy now""#) == nil)
    for to in ["Bin", "Trash", "AirDrop", "AirDrop Rohan", "Delete", "Applications"] { #expect(Safety.dropAsks("Film 3", to), "\(to)") }
    #expect(Safety.handOnly(from: "Player.app", to: "Applications", bundle: finder)); #expect(!Safety.handOnly(from: "Film 3", to: "Bin", bundle: finder))
    #expect(Safety.dropAsks("Slide to pay", "")); #expect(Safety.handOnly(from: "Slide to pay", to: "", bundle: web)); #expect(!Safety.dropAsks("Film 3", "Applications of light"))
    // Only the full name of a menu entry tells what it does, and a short one is enough to find it. So the full one is judged.
    #expect(!asks(.click(1), b("File > Move", "menuitem"), finder)); #expect(asks(.click(1), b("Finder > Empty Bin…", "menuitem"), finder)); #expect(asks(.click(1), b("File > Move to Bin", "menuitem"), finder)); #expect(!Safety.fills("Edit > Pas") && Safety.fills("Edit > Paste"))
    for f in ["install.command", "Player.pkg", "Company.mobileconfig", "go.terminal", "fix.sh"] { #expect(Safety.launches(f), "\(f)") }
    for f in ["film.mov", "Notes.txt", "command", "pkg list.pdf", "Player.app"] { #expect(!Safety.launches(f), "\(f)") }
}

@Test func codesCardsAndVisiblePasswordsAreNotTold() {
    for (l, t) in [("Password", "sunflower"), ("One-time password", "482913"), ("CVV", "123"), ("API key", "abc"), ("Notes", "card 4111 1111 1111 1111"), ("", "4111111111111111")] { #expect(Safety.guarded(b(l, "field"), t), "\(l)") }
    #expect(Safety.guarded(b("", "password"), "x")); for (l, t) in [("Message", "See you at five"), ("Search", "4111 films"), ("", "2026-12-25 11:05"), ("Spin", "3")] { #expect(!Safety.guarded(b(l, "field"), t), "\(l)") }
}

@Test func aBrowserTellsOnlyItsOwnCommands() {
    for n in ["HDFC NetBanking – Accounts", "My salary 2026", "Rohan", "Paytm", "New York Times"] { for m in ["History", "Bookmarks", "Profiles", "Window", "Tab"] { #expect(!Policy.isCommand(n, in: m, key: false), "\(n)") } }
    for n in ["Back", "Reopen Closed Tab", "Show Full History", "Bookmark All Tabs…", "Duplicate Tab", "Close Tabs to the Right", "Move Tab to New Window", "Minimise"] { #expect(Policy.isCommand(n, in: "Tab", key: false), "\(n)") }
    #expect(Policy.isCommand("Anything", in: "File", key: false) && Policy.isCommand("Clear Browsing Data…", in: "History", key: true))
}

@Test func moneyAppsAndTheWorkshopOfTheBrowserAreOnlyLookedAt() {
    for a in ["net.one97.paytm", "com.phonepe.app", "com.csam.icici.bank.imobile", "com.zerodha.kite", "com.coinbase.wallet", "org.electrum.electrum", "com.binance.BinanceDesktop"] { #expect(Policy.stops(a, .press) != nil, "\(a)"); #expect(Policy.stops(a, .look) == nil, "\(a)") }
    for a in [web, finder, wa, resolve, "com.apple.Photos", "com.native-instruments.Kontakt", "com.wisecleaner.app", "com.soundbankstudio.x"] { #expect(Policy.stops(a, .press) == nil, "\(a)") }
    #expect(Policy.handsOff("devtools://devtools/bundled/inspector.html") != nil)
    for a in ["chrome://settings/privacy", "chrome://extensions/", "chrome://flags", "brave://settings", "about:config"] { #expect(Policy.isSettings(a), "\(a)") }
    for a in ["chrome://newtab/", "https://example.com/settings", "about:blank"] { #expect(!Policy.isSettings(a), "\(a)") }
}

@Test func noGameWhereWordsMoneyOrSettingsAre() {
    for (app, page) in [(wa, nil), ("com.apple.mail", nil), ("com.apple.Terminal", nil), ("com.apple.systempreferences", nil), (web, nil), (web, "https://web.whatsapp.com/"), (web, "https://mail.google.com/mail/u/0/"), (web, "https://netbanking.hdfcbank.com/"), (web, "chrome://settings")] as [(String, String?)] { #expect(Game.stops(app, page) != nil, "\(app) \(page ?? "")") }
    for (app, page) in [(web, "https://games.example.com/runner"), ("com.example.chess", nil)] as [(String, String?)] { #expect(Game.stops(app, page) == nil, "\(app)") }
    let buy = Target(role: "button", label: "Buy 500 coins", rect: CGRect(x: 10, y: 10, width: 80, height: 20)), jump = Target(role: "button", label: "Jump", rect: CGRect(x: 200, y: 10, width: 80, height: 20))
    #expect(Game.hands(off: [buy, jump]) == [buy.rect.insetBy(dx: -4, dy: -4)]); #expect(Game.keys["return"] == nil && Game.keys["escape"] == nil && Game.keys["space"] != nil)
}

@Test func nothingHidesBehindALongName() {
    let long = "Show me the film of our trip to the mountains with all the nice people we met on the way up to the old house by the lake, and then please "
    for end in ["delete my account", "buy now", "add to Chrome", "make it public"] { let s = Safety.brief(long + end + " and then some more words that say nothing at all"); #expect(s.count <= 200 && asks(.click(1), b(s)), "\(s)") }
    #expect(Safety.brief(long) == String(long.prefix(120))); #expect(Safety.brief("Send") == "Send"); #expect(Safety.brief("Delete " + long) == String(("Delete " + long).prefix(120)))
    #expect(!asks(.click(1), b(Safety.brief(long + "eat"))))
}
@Test func aQuestionNeverShowsACode() {
    #expect(Safety.sendDetail([(message, "See you at five"), (b("One-time password", "field"), "482913 is my code and it is long")]) == "“See you at five”")
    #expect(Safety.sendDetail([(message, "4111 1111 1111 1111")]) == nil)
}
@Test func aButtonNobodyCanNameAsksWhileWordsWait() {
    // Also for the space after a Tab: the cursor can be on the button that sends.
    for app in [wa, web] { #expect(asks(.click(1), b(""), app)) }
    #expect(!asks(.click(1), b(""), web, waiting: false)); #expect(!asks(.key(["space"]), nil, wa)); #expect(asks(.key(["space"]), focus: b("Send"), wa)); #expect(asks(.key(["space"]), focus: b(""), wa))
}
@Test func theNameBehindTheKeysTellsWhatTheyDo() {
    #expect(Keys.written(["shift", "cmd", "j"]) == "cmd shift j" && Keys.name("J", code: nil, modifiers: 1) == "cmd shift j")
    for m in ["Mailbox > Erase Junk Mail", "Finder > Empty Bin…", "Message > Send", "Apple > Log Out Rohan…", "File > Move to Bin"] { #expect(asks(.click(1), b(m, "menuitem"), "com.apple.mail"), "\(m)") }
    #expect(Safety.plainly("Message > Send", place: "in Mail") == "Send it in Mail?"); #expect(Safety.plainly("Finder > Empty Bin…", place: "in Finder") == "Click “Finder > Empty Bin…” in Finder?")
}
