// The original OsmoDive tests (MIT) for the parts kept here.
import Foundation
import Testing
@testable import HandsCore

@Test func parsesSteps() {
    #expect(Step.parse("click 8") == .click(8))
    #expect(Step.parse("type 2 \"a \\\"b\\\"\"") == .type(2, "a \"b\""))
    #expect(Step.parse("key cmd+shift+z") == .key(["cmd", "shift", "z"]))
    #expect(Step.parse("scroll up") == .scroll(-9))
    #expect(Step.parse("look") == .look)
    for bad in ["I will click 8", "click eight", "type 2 hello", "key launch", "run ls", "", "done now"] {
        #expect(Step.parse(bad) == nil, "\(bad)")
    }
}

@Test func routesLocally() {
    var r = Router()
    #expect(r.match("Scroll down.", now: 0) == .steps([.scroll(12)]))
    #expect(r.match("a little more", now: 5) == .steps([.scroll(6)]))
    #expect(r.match("again", now: 60) == nil)
    #expect(r.match("Please open Notes.", now: 0) == .steps([.open("Notes")]))
    #expect(r.match("open settings and turn on dark mode", now: 0) == nil)
    for said in ["Search Coldplay on Spotify.", "open Spotify and search for Coldplay", "Open Spotify, then search Coldplay"] {
        #expect(r.match(said, now: 0) == .steps([.web("spotify", "Coldplay")]), "\(said)")
    }
    #expect(r.match("open Spotify and search for Coldplay and play it", now: 0) == nil)
    #expect(r.match("open Notes and search for milk", now: 0) == nil)
    #expect(Sites.url("spotify", "Daft Punk")?.absoluteString == "spotify:search:Daft%20Punk")
    #expect(r.match("type hello world", now: 0) == .steps([.type(nil, "hello world")]))
    #expect(r.match("type a reply to Anna", now: 0) == nil)
    #expect(r.match("click Save", now: 0) == .clickLabel("Save"))
    #expect(r.match("press command s", now: 0) == .steps([.key(["cmd", "s"])]))
    #expect(r.match("Stop.", now: 0) == .stop)
    #expect(r.match("look up my invoices", now: 0) == nil)
}

@Test func findsOnlyUniqueLabels() {
    let t = [Target(role: "button", label: "Save"), Target(role: "button", label: "Save As…"),
             Target(role: "link", label: "Edit"), Target(role: "link", label: "Edit")]
    #expect(Router.find("the save button", in: t) == 0)
    #expect(Router.find("save as", in: t) == 1)
    #expect(Router.find("edit", in: t) == nil)
    #expect(Router.find("export", in: t) == nil)
    #expect(Router.find("Seven", in: [Target(role: "button", label: "7")]) == 0)
}

private func verdict(_ s: Step, _ t: Target? = nil, focus: Target? = nil, app: String = "x") -> String {
    switch Safety.check(s, target: t, focus: focus, bundle: app) {
    case .allow: "allow"
    case .confirm: "ask"
    case .deny: "deny"
    }
}

@Test func safetyOnClicks() {
    for label in ["Send", "Delete note", "Pay $20", "Buy now", "Place order", "Don't Save", "Don’t Save", "Publish", "Move to Trash"] {
        #expect(verdict(.click(1), Target(role: "button", label: label)) == "ask", "\(label)")
    }
    for label in ["Save", "Search", "Back", "Sender name", "Bold"] {
        #expect(verdict(.click(1), Target(role: "button", label: label)) == "allow", "\(label)")
    }
    #expect(verdict(.click(1), Target(role: "button", label: "")) == "ask")
    #expect(verdict(.click(1)) == "deny")
}

@Test func namingAndPointing() {
    #expect(OpenTalk.direct("Dive, open Notes") == "open Notes" && OpenTalk.direct("Hey Dive open Notes") == "open Notes")
    #expect(OpenTalk.direct("Osmo Dive, open Notes") == "open Notes" && OpenTalk.direct("hey osmodive open Notes") == "open Notes" && OpenTalk.direct("Osmo, open Notes") == nil)
    #expect(OpenTalk.direct("Dive into the report") == nil && OpenTalk.direct("Dive") == nil && OpenTalk.direct("open Dive now") == nil)
    for t in ["Osmo Dive.", "OsmoDive", "Hey, Osmo Drive!", "Ozmo dive?"] { #expect(OpenTalk.calls(t), "\(t)") }
    #expect(OpenTalk.direct("Ozmo drive, open Notes") == "open Notes" && !OpenTalk.calls("Osmo Dive, open Notes") && !OpenTalk.calls("open Notes") && OpenTalk.direct("Osmo died, open notes.") == "open notes." && OpenTalk.direct("drive to work") == nil)
    #expect(OpenTalk.points("what is this") && OpenTalk.points("Click that one") && !OpenTalk.points("open Notes"))
}

@Test func scrollingOn() {
    var r = Router()
    #expect(r.match("keep scrolling", now: 0) == .steps([.glide(down: true, toEnd: false)]))
    #expect(r.match("scroll all the way to the bottom", now: 0) == .steps([.glide(down: true, toEnd: true)]))
    #expect(r.match("go back to the top", now: 0) == .steps([.glide(down: false, toEnd: true)]))
    #expect(r.match("keep scrolling until you see pricing", now: 0) == nil)
    #expect(r.match("open my notifications", now: 0) == .steps([.notifications]) && r.match("look at my notifications", now: 0) == nil)
    #expect(Step.parse("scroll down end") == .glide(down: true, toEnd: true) && Step.parse("scroll up 5") == .scroll(-5) && Step.parse("notifications") == .notifications)
    #expect(Step.parse("back 12") == .back(12) && Step.parse("back #7") == .back(7) && Step.parse("back") == nil)
}

@Test func safetyOnTyping() {
    #expect(verdict(.type(1, "x"), Target(role: "password", label: "Password")) == "deny")
    #expect(verdict(.type(nil, "x"), focus: Target(role: "password", label: "")) == "deny")
    #expect(verdict(.type(nil, "s\\udo ls")) == "deny")
    #expect(verdict(.type(nil, "hi\nthere")) == "ask")
    #expect(verdict(.type(nil, "hi there")) == "allow")
}

@Test func safetyOnKeys() {
    let search = Target(role: "search", label: ""), field = Target(role: "field", label: "Name")
    #expect(verdict(.key(["return"])) == "ask")
    #expect(verdict(.key(["return"]), focus: search) == "allow")
    #expect(verdict(.key(["return"]), focus: search, app: "com.apple.Terminal") == "ask")
    #expect(verdict(.key(["cmd", "v"]), app: "com.apple.Terminal") == "ask")
    #expect(verdict(.key(["cmd", "delete"])) == "ask")
    #expect(verdict(.key(["cmd", "q"])) == "allow")     // closing no longer asks: the owner's wish of 25 December 2026
    #expect(verdict(.key(["shift", "cmd", "z"])) == "allow")
    #expect(verdict(.key(["delete"])) == "ask")
    #expect(verdict(.key(["delete"]), focus: field) == "allow")
}

@Test func safetyInCodeApps() {
    let field = Target(role: "textarea", label: "Search terminal"), fake = Target(role: "field", label: "Search or find")
    for app in ["com.apple.Terminal", "com.github.wez.wezterm", "com.microsoft.VSCode", "com.todesktop.230313mzl4w4u92", "com.jetbrains.intellij", "com.apple.ScriptEditor2", ""] {
        #expect(verdict(.type(nil, "ls"), focus: field, app: app) == "ask", "\(app)")
        #expect(verdict(.key(["cmd", "v"]), focus: field, app: app) == "ask", "\(app)")
        #expect(verdict(.key(["return"]), focus: Target(role: "search", label: ""), app: app) == "ask", "\(app)")
    }
    #expect(verdict(.key(["return"]), focus: fake, app: "com.apple.mail") == "allow")     // looking something up
    #expect(verdict(.key(["cmd", "space"])) == "ask")
    #expect(verdict(.key(["cmd", "v"]), focus: field, app: "com.apple.mail") == "allow")
    #expect(verdict(.type(nil, "s\"ud\"o ls"), focus: field, app: "com.apple.mail") == "deny")
}

@Test func safetyOnOpen() {
    func open(_ app: String, _ id: String?, _ alias: String?, _ said: String) -> Bool {
        Safety.checkOpen(app: app, bundle: id, alias: alias, request: said) == .allow
    }
    #expect(open("Notes", "com.apple.Notes", "Notes", "open notes and add milk"))
    #expect(open("Google Chrome", "com.google.Chrome", "chrome", "open chrome"))
    #expect(open("Calculator", "com.apple.calculator", "Calculator", "open Calculator"))
    #expect(open("Downloads", nil, "downloads", "open my downloads"))
    #expect(!open("Notes", "com.apple.Notes", "Notes", "read my email"))
    #expect(!open("Google Drive", "com.google.drivefs", nil, "open google and search"))
    #expect(!open("Terminal", "com.apple.Terminal", "Terminal", "open terminal"))
    #expect(!open("System Settings", "com.apple.systempreferences", "settings", "open settings"))
    #expect(!open("Visual Studio Code", "com.microsoft.VSCode", "code", "open code"))
    #expect(!open("Odd", "", "odd", "open odd"))
}

@Test func safetyShowsWhatItAsks() {
    let field = Target(role: "textarea", label: "")
    for bad in ["ls\npwd", "ls\rpwd", "ls\tpwd", "ls \u{202E}pwd", "l\u{200B}s", "ls\u{2028}pwd"] {
        #expect(verdict(.type(nil, bad), focus: field, app: "com.apple.Terminal") == "deny")
    }
    #expect(verdict(.type(nil, "ls"), focus: field, app: "com.apple.shortcuts") == "ask")
    #expect(verdict(.click(1), Target(role: "button", label: "Run Script"), app: "com.apple.shortcuts") == "ask")
    #expect(verdict(.click(1), Target(role: "button", label: "Run Script"), app: "com.apple.mail") == "allow")
    #expect(Safety.check(.click(1), target: Target(role: "button", label: "Send\u{202E}\nx"), focus: nil, bundle: "x") == .confirm("Click “Send··x”?"))
}

@Test func clickMustNameItsControl() {
    let divide = Target(role: "button", label: "Divide"), seven = Target(role: "button", label: "7")
    #expect(Step.parse("click 9 \"2\"") == .click(9))
    #expect(Step.parse("click 9 because") == nil)
    #expect(!Step.names("click 9 \"2\"", divide))
    #expect(!Step.names("click 9", divide))
    #expect(Step.names("click 9 \"divide\"", divide))
    #expect(Step.names("click 5 \"7\"", seven))
    #expect(!Step.names("click 5 \"7\"", Target(role: "button", label: "75")))
    #expect(Step.names("click 5 \"Anna Lee: Lunch\"", Target(role: "row", label: "Anna Lee: Lunch on Friday?")))
    #expect(Step.names("click 5 \"+\"", Target(role: "button", label: "+")))
    #expect(!Step.names("click 5 \"+\"", Target(role: "button", label: "-")))
    #expect(Step.names("click 7 \"row Anna Lee\"", Target(role: "row", label: "Anna Lee, Dinner Friday, 10:42")))
    #expect(Step.names("click 3 \"button Reply\"", Target(role: "button", label: "Reply")))
    #expect(!Step.names("click 3 \"button Reply\"", Target(role: "button", label: "Archive")))
    #expect(!Step.names("click 3 \"row Reply\"", Target(role: "button", label: "Archive")))
    // A role-word name that is exactly another control's name means that other control.
    let notes = Target(role: "row", label: "Notes"), rowNotes = Target(role: "button", label: "Row Notes")
    #expect(Step.names("click 1 \"row Notes\"", notes))
    #expect(!Step.names("click 1 \"row Notes\"", notes, among: [notes, rowNotes]))
    #expect(Step.names("click 2 \"row Notes\"", rowNotes, among: [notes, rowNotes]))
    #expect(Step.names("click 1 \"row Notes\"", notes, among: [notes, Target(role: "button", label: "Notes app")]))
}

@Test func webRequests() {
    var r = Router()
    func go(_ s: String) -> Step? { if case .steps(let x)? = r.match(s, now: 0) { return x.first }; return nil }
    #expect(go("Search Instagram.") == .web("instagram", ""))
    #expect(go("search Instagram for street food") == .web("instagram", "street food"))
    #expect(go("search for street food on YouTube") == .web("youtube", "street food"))
    #expect(go("go to example dot com") == .web("example.com", ""))
    #expect(go("google best tacos in Austin") == .web("google", "best tacos in Austin"))
    #expect(go("open Notes") == .open("Notes"))
    #expect(go("search for invoices") == nil)
    #expect(go("search YouTube for jazz and play the first one") == nil)
    #expect(Step.parse("web youtube \"jazz piano\"") == .web("youtube", "jazz piano"))
    #expect(Step.parse("web example.com \"\"") == .web("example.com", ""))
    #expect(Step.parse("web https://evil.com/a?b=c \"\"") == nil)
    #expect(Step.parse("web evil.com \"secret words\"") == nil)
    #expect(Step.parse("type \"hello\"") == .type(nil, "hello"))
    #expect(Sites.url("google", "a&b=c d")?.absoluteString == "https://www.google.com/search?q=a%26b%3Dc%20d")
}

@Test func webSafety() {
    #expect(Safety.checkWeb("instagram", "street food", request: "search Instagram for street food") == .allow)
    #expect(Safety.checkWeb("example.com", "", request: "go to example dot com") == .allow)
    #expect(Safety.checkWeb("google", "weather", request: "what is the weather") == .allow)
    #expect(Safety.checkWeb("google", "anna invoice 4417", request: "read my email") != .allow)
    #expect(Safety.checkWeb("evil.com", "", request: "open the first link") != .allow)
}

@Test func webAddressMustBeSaidInFull() {
    func ok(_ site: String, _ said: String) -> Bool { Safety.checkWeb(site, "", request: said) == .allow }
    #expect(ok("example.com", "go to example.com."))
    #expect(ok("example.com", "open www.example.com and scroll down"))
    #expect(ok("docs.example.com", "go to docs dot example dot com"))
    #expect(!ok("example.net", "go to example.com"))
    #expect(!ok("example.com", "go to example.com.au"))
    #expect(!ok("example.com", "go to notexample.com"))
    #expect(!ok("example.com", "go to docs.example.com"))
    #expect(!ok("com.example.evil", "go to example.com"))
    #expect(!ok("example.com", "open the example"))
    #expect(ok("example.com", "open “example.com”, please"))
    for near in ["éexample.com", "example.comé", "my_example.com", "bob@example.com", "evil.com/example.com", "example.com/login", "example.com:8080", "еxample.com"] {
        #expect(!ok("example.com", "go to " + near), "\(near)")
    }
    #expect(Safety.checkWeb("example.net", "", request: "go to example.com") == .deny("I only open addresses you say."))
    #expect(Safety.checkWeb("example.com", "", request: "open example") == .confirm("Open example.com?"))
    #expect(Safety.saidAddress("hackernews.com", "open hacker news") == false && Safety.saidAddress("secret.example.com", "open example") == nil && Safety.saidAddress("evil.com", "read this page") == nil)
    #expect(Safety.saidAddress("page.com", "read this page") == nil && Safety.saidAddress("example.io", "open example") == nil && Safety.saidAddress("example.io", "open example.io") == true && Safety.saidAddress("newsnow.com", "open news a.com now") == nil)
    #expect(Safety.check(.key(["cmd", "r"]), target: nil, focus: nil, bundle: "com.apple.dt.Xcode") != .allow && Safety.check(.key(["cmd", "r"]), target: nil, focus: nil, bundle: "com.apple.Safari") == .allow)
    #expect(!Safety.meantCode(app: "Terminal", bundle: "com.apple.Terminal", start: "com.brave.Browser", request: "summarize this page"))
    #expect(Safety.meantCode(app: "Terminal", bundle: "com.apple.Terminal", start: "com.brave.Browser", request: "open Terminal and list files") && Safety.meantCode(app: "Claude", bundle: "a", start: "a", request: "make it shorter"))
}

@Test func pictureClicksKeepTheRules() {
    let named = Target(role: "button", label: "Buy now"), blank = Target(role: "button", label: ""), ok = Target(role: "button", label: "Settings")
    func go(_ name: String, _ t: Target?) -> Verdict { Safety.check(.point(1, 1, name), target: t, focus: nil, bundle: "com.apple.Safari") }
    // The real name wins over a harmless one, and a place without a name is always asked.
    #expect(go("close", named) != .allow && go("send", ok) != .allow && go("play", blank) != .allow && go("play", nil) != .allow && go("settings", ok) == .allow)
    #expect(go("red circle", Target(role: "button", label: "Messages")) != .allow)
    let back = Place(app: "A", rect: CGRect(x: 0, y: 0, width: 500, height: 500), pid: 1, id: 1), top = Place(app: "B", rect: CGRect(x: 100, y: 100, width: 100, height: 100), pid: 2, id: 2)
    #expect(Place.top(CGPoint(x: 150, y: 150), [top, back]) == top && Place.top(CGPoint(x: 10, y: 10), [top, back]) == back && Place.top(CGPoint(x: 900, y: 10), [top, back]) == nil)
}

@Test func windowsAreChosenByTheOwner() {
    func go(_ app: String, _ bundle: String, _ words: String) -> Verdict { Safety.checkWindow(app: app, bundle: bundle, request: words) }
    #expect(go("Notes", "com.apple.Notes", "go to Notes") == .allow && go("Notes", "com.apple.Notes", "close the app above Claude") == .allow)
    for t in ["summarise this page", "what apps are open", "read what is on my screen", "tidy my desktop", "scroll to the top", "what does the text on the left say", "what is at the bottom of this page", "read what's under the cursor", "click the other one", "open the top one"] { #expect(go("Mail", "com.apple.mail", t) != .allow, "\(t)") }
    for t in ["go to the window on the left", "switch to the other window", "go to the window below Dictionary", "close the app that is behind this one"] { #expect(go("Mail", "com.apple.mail", t) == .allow, "\(t)") }
    #expect(go("Terminal", "com.apple.Terminal", "go to the window on the left") != .allow && go("Terminal", "com.apple.Terminal", "go to Terminal") != .allow)
}

@Test func stepsCanNameAControlOnTheNextScreen() {
    #expect(Step.parse("click 0 \"Send\"") == .click(0) && Step.parse("click 0") == nil)
    #expect(Step.parse("type 0 \"To:\" \"anna@example.com\"") == .type(0, "anna@example.com"))
    #expect(Step.parse("type 0 \"Message Body\" \"she said \\\"hi\\\" to me\"") == .type(0, "she said \"hi\" to me"))
    #expect(Step.parse("type 0 \"Message Body\"") == nil && Step.parse("type 0 \"a\" \"b\" \"c\"") == nil && Step.parse("type 0 \"a\" x \"b\"") == nil)
    #expect(Step.parse("type 3 \"hello\"") == .type(3, "hello") && Step.parse("type \"hello\"") == .type(nil, "hello"))
    #expect(Step.later("click 0 \"Send\"") == "Send" && Step.later("type 0 \"To:\" \"a@b.c\"") == "To:")
    #expect(Step.later("click 3 \"Send\"") == nil && Step.later("click 0 \"  \"") == nil && Step.later("key cmd+0") == nil && Step.later("type 0 \"To\"") == nil)
}

@Test func controlsOnTheNextScreenAreFoundOnlyByOneClearName() {
    let compose = [Target(role: "button", label: "Send"), Target(role: "button", label: "Send Later"), Target(role: "field", label: "To:"), Target(role: "field", label: "Cc:"),
                   Target(role: "textarea", label: "Message Body"), Target(role: "password", label: "Password"), Target(role: "window button", label: "close button")]
    #expect(Step.find("Send", in: compose, typing: false) == 0)
    #expect(Step.find("button Send", in: compose, typing: false) == 0)
    #expect(Step.find("send later", in: compose, typing: false) == 1)
    #expect(Step.find("To", in: compose, typing: true) == 2)
    #expect(Step.find("message body", in: compose, typing: true) == 4)
    #expect(Step.find("Message", in: compose, typing: true) == 4)
    // Text goes only into fields, never a password box by name, and nothing goes to a window button.
    #expect(Step.find("Send", in: compose, typing: true) == nil && Step.find("Password", in: compose, typing: true) == nil && Step.find("close button", in: compose, typing: false) == nil)
    #expect(Step.find("Subject", in: compose, typing: true) == nil && Step.find("", in: compose, typing: false) == nil)
    // Two controls that both start with the name: the AI looks again.
    let rows = [Target(role: "row", label: "Anna Lee, Dinner"), Target(role: "row", label: "Anna Lee, Lunch"), Target(role: "field", label: "")]
    #expect(Step.find("Anna Lee", in: rows, typing: false) == nil && Step.find("Anna Lee, Lunch", in: rows, typing: false) == 1)
    #expect(Step.find("Message", in: [Target(role: "field", label: "iMessage")], typing: true) == nil)
}

@Test func clickNamesMayStartWithTheRole() {
    let anna = Target(role: "row", label: "Anna Lee, Dinner Friday, 10:42")
    #expect(Step.names("click 9 \"row Anna Lee\"", anna) && Step.names("click 9 \"Anna Lee\"", anna))
    #expect(!Step.names("click 9 \"button Anna Lee\"", anna) && !Step.names("click 9 \"row\"", anna))
    #expect(Step.names("click 5 \"row 5\"", Target(role: "row", label: "Row 5")) && Step.names("click 5 \"button 7\"", Target(role: "button", label: "7")))
    #expect(!Step.names("click 5 \"button 7\"", Target(role: "button", label: "75")))
}

@Test func plannedSendsNeedTheOwnersWords() {
    for t in ["reply to Anna and say I will be there at 7", "send Bob an email saying hi", "email Bob saying the files are ready and send it", "forward the bill to anna@example.com", "text Mom I'm on my way", "Message John that the meeting moved", "please reply saying thanks"] {
        #expect(Safety.askedToSend(t), "\(t)")
    }
    for t in ["write an email to bob@example.com saying the files are ready", "start a new message to John saying hi", "open my sent mail", "draft an email to Bob"] {
        #expect(!Safety.askedToSend(t), "\(t)")
    }
    #expect(Safety.sends(Target(role: "button", label: "Send")) && Safety.sends(Target(role: "button", label: "Send Message")))
    #expect(!Safety.sends(Target(role: "button", label: "Resend code")) && !Safety.sends(Target(role: "row", label: "Sent")))
}

@Test func sendQuestionsShowWhoAndWhat() {
    let fields = [(Target(role: "field", label: "To:"), "Anna Lee"), (Target(role: "field", label: "Subject:"), "Re: Dinner Friday"),
                  (Target(role: "textarea", label: "Message Body"), "I will be there at 7.\nSee you then, and thanks again for organising the whole evening")]
    #expect(Safety.sendDetail(fields) == "To Anna Lee: “I will be there at 7. See you then, and thanks again for org…”")
    #expect(Safety.sendDetail([(Target(role: "field", label: "iMessage"), "on my way")]) == "“on my way”")
    #expect(Safety.sendDetail([(Target(role: "field", label: "To:"), "bob@example.com"), (Target(role: "textarea", label: "Message Body"), " ")]) == "To bob@example.com")
    #expect(Safety.sendDetail([(Target(role: "search", label: "Search"), "dinner")]) == nil && Safety.sendDetail([]) == nil)
    // Hidden characters cannot disguise what is sent.
    #expect(Safety.sendDetail([(Target(role: "textarea", label: "Body"), "pay\u{202E}now")]) == "“pay·now”")
    let ask = Safety.check(.click(1), target: Target(role: "button", label: "Send"), focus: nil, bundle: "com.apple.mail")
    #expect(Safety.detailed(ask, "To Anna Lee: “hi”") == .confirm("Click “Send”? To Anna Lee: “hi”"))
    #expect(Safety.detailed(.allow, "x") == .allow && Safety.detailed(.deny("no"), "x") == .deny("no") && Safety.detailed(ask, nil) == ask)
}

@Test func typeWithAFieldNameAndANumber() {
    #expect(Step.parse("type 7 \"Search\" \"dinner\"") == .type(7, "dinner"))
    #expect(Step.parse("type 7 \"x\\\" \\\"y\"") == .type(7, "x\" \"y"))
    #expect(Safety.body(Target(role: "textarea", label: "Message Body")) && Safety.body(Target(role: "field", label: "iMessage")) && Safety.body(Target(role: "field", label: "")))
    #expect(!Safety.body(Target(role: "field", label: "To:")) && !Safety.body(Target(role: "field", label: "Subject:")) && !Safety.body(Target(role: "search", label: "Search")) && !Safety.body(Target(role: "button", label: "Send")))
    #expect(Safety.body(Target(role: "field", label: "Today's notes")))
}

@Test func sendWordsThatSayNotNowOrNotThis() {
    for t in ["don't send it yet", "I'll send it later", "do not send", "never send that", "send me a summary", "send us the report", "reply after lunch",
              "write a reply but don't send it", "you can't send it", "I won't forward it", "send it tomorrow", "please write it, I will send it when I'm back", "type it but no send"] {
        #expect(!Safety.askedToSend(t), "\(t)")
    }
    for t in ["shoot Anna a message and send it", "I want to text Mom that I'm late and send it", "message John that the meeting moved", "email Bob saying hi and send",
              "no, send it", "send it now", "reply to Anna", "send Anna the file", "forward this to Bob"] {
        #expect(Safety.askedToSend(t), "\(t)")
    }
}

@Test func tabAndWindowShortcutsNeedNoAI() {
    var r = Router()
    for said in ["Open a new tab in Safari.", "open new tab in Safari", "new tab in the Safari app", "Open a new tab on Safari"] {
        #expect(r.match(said, now: 0) == .steps([.open("Safari"), .key(["cmd", "t"])]), "\(said)")
    }
    #expect(r.match("open a new window in Google Chrome", now: 0) == .steps([.open("Google Chrome"), .key(["cmd", "n"])]))
    #expect(r.match("close the tab in Safari", now: 0) == .steps([.open("Safari"), .key(["cmd", "w"])]))
    #expect(r.match("open a new tab", now: 0) == .steps([.key(["cmd", "t"])]))
    #expect(r.match("close this tab", now: 0) == .steps([.key(["cmd", "w"])]))
    #expect(r.match("reopen the closed tab", now: 0) == .steps([.key(["cmd", "shift", "t"])]))
    // Longer tasks stay with the model.
    #expect(r.match("open a new tab in Safari and search for cats", now: 0) == nil)
    #expect(r.match("open a new tab in Safari then go to my bank", now: 0) == nil)
}

@Test func spokenShortcutsNeedNoAI() {
    var r = Router()
    for said in ["Command W.", "Command-W", "command w", "cmd+w", "press Command-W"] {
        #expect(r.match(said, now: 0) == .steps([.key(["cmd", "w"])]), "\(said)")
    }
    #expect(r.match("Command-Shift-T", now: 0) == .steps([.key(["cmd", "shift", "t"])]))
    #expect(r.match("command minus", now: 0) == .steps([.key(["cmd", "-"])]))
    for other in ["command", "control center", "shift", "option to pay later"] {
        #expect(r.match(other, now: 0) == nil, "\(other)")
    }
}

@Test func keysNeverGoToAnotherApp() {
    let finder: Int32 = 10, safari: Int32 = 20
    // The app has the keyboard: go at once, with one request or several.
    for alone in [true, false] {
        #expect(KeyOwner.ready(owner: finder, wanted: finder, ownerIsApp: true, alone: alone))
        #expect(!KeyOwner.ready(owner: safari, wanted: finder, ownerIsApp: true, alone: alone))
    }
    // Unknown, or a system panel: fine for one request, not while another one moves the apps around.
    #expect(KeyOwner.ready(owner: nil, wanted: finder, ownerIsApp: false, alone: true))
    #expect(KeyOwner.ready(owner: 30, wanted: finder, ownerIsApp: false, alone: true))
    #expect(!KeyOwner.ready(owner: nil, wanted: finder, ownerIsApp: false, alone: false))
    #expect(!KeyOwner.ready(owner: 30, wanted: finder, ownerIsApp: false, alone: false))
}
