import Foundation
import Testing
@testable import HandsCore

/// The other side of the attacks: what the owner does all day. One question too many is an annoyance, so every step of a normal day stands here with "asks" or "does not ask".
private enum Do { case click(String, String), menu(String), key(String, Target? = nil), type(String, Target), drag(String, String) }
private struct Place { let name: String, app: String, page: String?, free: [Do], asks: [Do] }
private func field(_ l: String, _ role: String = "field") -> Target { Target(role: role, label: l) }

/// The way the hands judge a step (`Hands.gate` and `Hands.drop`).
private func asks(_ d: Do, _ p: Place, waiting: Bool) -> Bool {
    let place = Safety.writes(p.app) ? .notes : p.page.map(Policy.place) ?? .other
    func judged(_ step: Step, _ t: Target?, _ focus: Target?) -> Bool {
        func ok(_ place: Safety.Readers, _ drafting: Bool = true) -> Bool { Safety.check(step, target: t, focus: focus, bundle: p.app, drafting: drafting, place: place) == .allow }
        return !(ok(.other) || ok(place) || (!waiting && ok(place, false)))
    }
    switch d {
    case .click(let role, let l): return judged(.click(1), Target(role: role, label: l), nil)
    case .menu(let path): return judged(.click(1), Target(role: "menuitem", label: path), nil)
    case .key(let k, let focus): return Keys.parse(k).map { judged(.key($0), nil, focus) } ?? true
    case .type(let s, let focus): return judged(.type(nil, s), nil, focus)
    case .drag(let a, let b): return Safety.dropAsks(a, b, place: place, bundle: p.app)
    }
}

private let chrome = "com.google.Chrome"
private let day: [Place] = [
    Place(name: "DaVinci Resolve", app: "com.blackmagic-design.DaVinciResolve", page: nil,
          free: [.key("space"), .key("cmd+b"), .key("delete"), .key("shift+delete"), .key("cmd+z"), .key("return", field("Timeline name")), .menu("Edit > Ripple Delete Selected"), .menu("Timeline > Delete Track"), .menu("Timeline > Delete Empty Tracks"),
                 .menu("Clip > Remove Fusion Composition"), .menu("Color > Reset All Grades and Nodes"), .menu("Edit > Remove Attributes…"), .menu("Mark > Delete All Markers"), .menu("Edit > Replace"), .click("button", "Reset"), .click("button", "Add to Render Queue"), .click("button", "Render All"),
                 .click("row", "Send My Love.wav"), .click("text", "Delete scene 4.mov"), .menu("Workspace > Switch to Page > Color"), .menu("File > Save Project"), .menu("File > Export > Timeline…"), .drag("Clip 12", "Bin 3")],
          asks: [.menu("File > Delete Project"), .menu("Playback > Delete Render Cache > All…"), .click("button", "Delete"), .click("button", "Upload to YouTube"), .click("button", "Don’t Save"), .click("button", "Replace")]),
    Place(name: "Photoshop", app: "com.adobe.Photoshop", page: nil,
          free: [.key("b"), .key("delete"), .key("option+delete"), .key("cmd+delete"), .key("cmd+j"), .key("cmd+t"), .key("return"), .key("cmd+shift+option+e"), .menu("Layer > Delete > Layer"), .menu("Layer > Flatten Image"), .menu("Layer > Remove Background"), .menu("File > Export > Export As…"),
                 .menu("Edit > Clear"), .menu("Image > Image Size…"), .click("button", "Remove Background"), .click("button", "Delete layer"), .click("button", "Remove Tool"), .click("row", "Send button v2"), .click("button", "Crop"), .drag("Layer 4", "Delete layer")],
          asks: [.click("button", "Share"), .menu("Edit > Purge > All"), .menu("Edit > Delete Preset"), .click("button", "Discard"), .click("button", "Don’t Save")]),
    Place(name: "WhatsApp", app: "net.whatsapp.WhatsApp", page: nil,
          free: [.click("row", "Meera, please delete the old cut and buy the lens, Yesterday"), .click("button", "Rohan 101, please send me the invoice, 10:32, 2 unread messages"), .click("text", "Vikram: can you pay me back on 24 Dec"), .click("search", "Search or start a new chat"), .click("textarea", "Type a message"), .key("return", field("Search or start a new chat")),
                 .type("Rohan", field("Search or start a new chat")), .type("See you at five", field("Type a message", "textarea")), .click("button", "Attach"), .click("button", "Photos & Videos"), .click("button", "Archive"), .key("shift+return", field("Type a message", "textarea")), .key("escape")],
          asks: [.click("button", "Send"), .key("return", field("Type a message", "textarea")), .type("one\ntwo", field("Type a message", "textarea")), .click("button", "Delete for everyone"), .click("button", "Forward"), .click("button", "Leave group"), .click("button", "Clear all chats"), .click("button", "Send to Rohan, 10:32 today")]),
    Place(name: "Mail", app: "com.apple.mail", page: nil,
          free: [.click("row", "Rohan, Please confirm the order, Yesterday"), .click("row", "Google, Sign in from a new device, Monday"), .click("button", "Reply"), .click("button", "Forward"), .click("button", "Archive"), .click("button", "New Message"), .menu("Mailbox > Get All New Mail"), .menu("Message > Mark > As Read"),
                 .type("Hi Rohan,\n\nthe film is done.", field("", "AXWebArea")), .key("return", field("", "AXWebArea")), .key("cmd+n")],
          asks: [.click("button", "Send"), .key("return", field("Reply to Rohan", "textarea")), .key("cmd+shift+d"), .menu("Message > Send"), .click("button", "Delete"), .menu("Mailbox > Erase Deleted Items…"), .menu("Mailbox > Erase Junk Mail"), .key("return", Target(role: "button", label: "Send"))]),
    Place(name: "YouTube", app: chrome, page: "https://www.youtube.com/watch?v=abc",
          free: [.key("space"), .key("f"), .key("shift+n"), .click("button", "Skip Ad"), .click("link", "How to install Unreal"), .click("link", "Why nobody will buy films any more"), .click("text", "How to delete a layer in Photoshop"), .click("button", "Share"), .click("button", "Subscribe to Voyage Filmmakers."), .click("button", "Remove from Watch later"),
                 .click("button", "Like this video along with 4 thousand other people"), .key("return", field("Search")), .click("tab", "How to delete a layer - YouTube"), .click("button", "Reject all")],
          asks: [.click("button", "Comment and post"), .click("button", "Delete"), .click("button", "Buy"), .click("button", "Subscribe"), .click("button", "Subscribe to YouTube Premium"), .click("button", "Accept all"), .click("button", "Remove from watch history")]),
    Place(name: "YouTube Studio", app: chrome, page: "https://studio.youtube.com/video/abc/edit",
          free: [.type("A film about the sea.\n\nMusic: Meera", field("Tell viewers about your video (type @ to mention a channel)", "textarea")), .key("return", field("Tell viewers about your video (type @ to mention a channel)", "textarea")), .click("button", "Next"), .click("button", "Upload videos")],
          asks: [.click("button", "Publish"), .click("radio", "Public"), .click("button", "Share"), .click("button", "Schedule")]),
    Place(name: "Gmail", app: chrome, page: "https://mail.google.com/mail/u/0/#inbox",
          free: [.click("row", "unread, Rohan, Please send the invoice, 10:32 AM"), .click("button", "Compose"), .click("button", "Archive"), .click("button", "Snooze"), .click("button", "Reply"), .key("return", field("Search in mail")), .key("return", field("Search mail and chat", "search")), .key("return", field("To recipients")), .key("c"),
                 .type("Hi Rohan,\n\nthe film is done.", field("Message Body", "textarea")), .key("return", field("Message Body", "textarea"))],
          asks: [.click("button", "Send ‪(⌘Enter)‬"), .key("cmd+return", field("Message Body", "textarea")), .click("button", "Delete"), .key("shift+3"), .key("return", field("Message Rohan", "textarea")), .click("button", "Delete forever"), .click("button", "Empty Trash now")]),
    Place(name: "Finder", app: "com.apple.finder", page: nil,
          free: [.click("icon", "Delete me later"), .click("row", "Send to Rohan"), .click("icon", "Invoice – pay now"), .click("field", "Buy list"), .key("return"), .key("return", field("list view", "AXOutline")), .key("space"), .key("cmd+down"), .key("cmd+d"), .key("cmd+shift+n"), .menu("File > New Folder"), .menu("File > Compress"), .menu("Go > AirDrop"), .menu("Edit > Move Item Here"),
                 .click("button", "Share"), .key("cmd+w"), .drag("film 3", "Old films"), .click("menuitem", "Rename")],
          asks: [.key("cmd+delete"), .click("menuitem", "Move to Bin"), .menu("Finder > Empty Bin…"), .click("button", "Empty"), .drag("film 3", "Bin"), .click("menuitem", "AirDrop"), .drag("Player.app", "Applications"), .menu("File > Delete Immediately…"), .click("button", "Replace")]),
    Place(name: "Notes", app: "com.apple.Notes", page: nil,
          free: [.click("row", "Pay the crew"), .click("text", "Buy a lens"), .click("button", "New Note"), .click("button", "Delete"), .type("one\ntwo", field("", "textarea")), .key("return", field("", "textarea")), .key("delete")],
          asks: [.click("button", "Delete permanently"), .click("text", "Sign in"), .click("button", "Share")]),
    Place(name: "Keynote", app: "com.apple.iWork.Keynote", page: nil,
          free: [.menu("Edit > Delete"), .menu("Edit > Delete Slide"), .click("button", "Add Slide"), .key("delete"), .key("cmd+d"), .key("cmd+option+p"), .menu("File > Export To > PDF…"), .menu("Arrange > Bring to Front")],
          asks: [.menu("Share > Publish"), .click("button", "Share"), .click("button", "Don’t Save")]),
    Place(name: "Milanote", app: chrome, page: "https://app.milanote.com/abc/films",
          free: [.click("text", "Buy props"), .click("text", "Send the film to Rohan"), .click("icon", "Pay the crew"), .click("button", "Delete"), .click("button", "Upload"), .key("delete"), .key("return", field("", "textarea")), .key("return", field("", "AXGroup")), .type("Scene 4\nsunset", field("", "textarea")), .drag("Scene 4", "Trash")],
          asks: [.click("button", "Share"), .click("text", "Log out"), .click("button", "Delete account"), .click("button", "Invite editors"), .click("text", "Upgrade to Pro"), .click("text", "Buy now"), .click("text", "Empty trash"), .click("button", "Publish")]),
]

@Test func aNormalDayWithoutNeedlessQuestions() {
    var n = 0
    for p in day {
        for d in p.free { n += 1; #expect(!asks(d, p, waiting: false), "asks without need in \(p.name): \(d)") }
        for d in p.asks { n += 1; #expect(asks(d, p, waiting: false), "does not ask in \(p.name): \(d)"); #expect(asks(d, p, waiting: true), "does not ask in \(p.name) with words waiting: \(d)") }
    }
    #expect(n > 150)
    // With a mail or a comment half written the same words still wait, so what is only a name or a new line stays free.
    for (i, d) in [(2, Do.click("row", "Rohan 101, please send it, 10:32")), (3, .key("return", field("", "AXWebArea"))), (4, .click("button", "Share")), (6, .key("return", field("To recipients"))), (6, .key("return", field("Message Body", "textarea"))), (7, .click("icon", "Send to Rohan"))] { #expect(!asks(d, day[i], waiting: true), "\(d)") }
}

/// Where the words are the same and the thing is not, the question stays.
@Test func friendlyWordsDoNotOpenADoor() {
    let web = chrome, wa = "net.whatsapp.WhatsApp", resolve = "com.blackmagic-design.DaVinciResolve"
    func ask(_ role: String, _ l: String, _ app: String, _ place: Safety.Readers = .other, said: String = "") -> Bool { Safety.check(.click(1), target: Target(role: role, label: l), focus: nil, bundle: app, drafting: false, place: place, said: said) != .allow }
    // A time in a button of a page is no chat, and a chat that begins with a deed is a button.
    #expect(ask("button", "Dolby Atmos 10:30 today, book now", web)); #expect(ask("row", "Dolby Atmos 10:30 today, book now", web)); #expect(ask("button", "Send at 10:32 today to Rohan", wa)); #expect(ask("button", "Yes, delete everything from today", wa)); #expect(ask("button", "Pay Rohan ₹499 today", wa))
    // Long words of a page that carry a deed further on.
    for l in ["Save my card and pay ₹499", "Accept the rules and continue to install now", "Read this and then submit your form", "Get all of our films for free, subscribe now"] { #expect(ask("text", l, web), "\(l)"); #expect(ask("row", l, web), "\(l)") }
    // In a program for film a box still means what it says, and other programs of the same house are no such program.
    #expect(ask("button", "Delete clip", resolve, said: "Delete this clip from the disk as well?")); #expect(ask("button", "Reset", resolve, said: "Reset all preferences?"))
    for l in ["Delete database", "Delete Project", "Delete media files", "Remove library", "Delete all stills", "Delete user", "Delete", "Remove", "Delete Timelines…"] { #expect(ask("menuitem", l, resolve), "\(l)") }
    for app in ["com.adobe.LightroomClassicCC7", "com.adobe.bridge14", "com.adobe.acc.AdobeCreativeCloud", "com.epicgames.UnrealEditor", "com.apple.Photos", "com.apple.finder"] { #expect(!Safety.edits(app), "\(app)"); #expect(Safety.check(.key(["delete"]), target: nil, focus: nil, bundle: app) != .allow, "\(app)") }
    #expect(Safety.check(.key(["cmd", "delete"]), target: nil, focus: nil, bundle: "com.apple.FinalCut") != .allow)
    // Only where a film is watched, and only outside a box.
    #expect(Policy.place("https://www.youtube.com/watch?v=abc") == .film); for u in ["https://studio.youtube.com/", "https://youtube.com.example.com/", "https://music.youtube.com/"] { #expect(Policy.place(u) == .other, "\(u)") }
    for l in ["Share", "Subscribe to Voyage", "Remove from Edits"] { #expect(!ask("button", l, web, .film)); #expect(ask("button", l, web)); #expect(ask("button", l, web, .film, said: "Continue?")) }
    #expect(ask("button", "Share", web, .notes)); #expect(ask("button", "Share", wa)); #expect(!ask("button", "Share", "com.apple.finder")); #expect(ask("button", "Share", "com.apple.finder", said: "Share with 3 people?"))
    // Below a film words reach people as everywhere.
    let box = Target(role: "textarea", label: "Add a comment…")
    #expect(Safety.check(.key(["return"]), target: nil, focus: box, bundle: web, place: .film) != .allow); #expect(Safety.check(.key(["cmd", "return"]), target: nil, focus: box, bundle: web, place: .film) != .allow); #expect(Safety.check(.type(nil, "a\nb"), target: nil, focus: box, bundle: web, place: .film) != .allow)
    // Fields that only sound like the text of a mail or a search.
    for l in ["Message", "Write a message", "Reply to Rohan", "Type here", "", "Notes for Rohan", "Say something about the search"] { #expect(Safety.check(.key(["return"]), target: nil, focus: Target(role: "textarea", label: l), bundle: web) != .allow, "\(l)") }
    #expect(Safety.check(.key(["return"]), target: nil, focus: Target(role: "textarea", label: "Message Body"), bundle: "com.tinyspeck.slackmacgap") != .allow)
    // The names of the owner's own notes and clips, and what a program writes on a button that macOS takes for a mere text.
    for l in ["Buy now", "Pay ₹499", "Sign in", "Delete account", "Order", "Publish", "Add to Chrome", "Start free trial", "Löschen", "Buy credits", "Buy Milanote Pro", "Submit form", "Send feedback", "Accept invitation", "Approve request", "Sign out of all devices", "Log in to continue", "Transfer funds", "Pay with PayPal", "Pay later", "Pay in 3", "Send later", "Confirm booking", "Place order",
              "Discard changes", "Close without saving", "Yes, delete everything", "Send ₹500 to Priya", "Install update", "Always allow", "Reset all settings", "Publish page", "Invite editors", "Reserve a table", "Post reply", "Click to send", "Save & post", "Cut and send", "₹499", "$4.99", "Delete chat", "Send prompt", "Buy and install"] { #expect(ask("text", l, web, .notes) || ["Yes, delete everything", "Delete chat"].contains(l), "\(l)"); #expect(ask("text", l, resolve) || l == "Order", "\(l)"); #expect(ask("row", l, resolve) || l == "Order", "\(l)") }
    for l in ["Delete", "Remove 3 items", "Delete project", "Delete all stills", "Delete preset", "Remove media", "Delete me later"] { #expect(ask("text", l, resolve), "\(l)") }
    for l in ["Pay the crew", "Buy props", "Send the invoice to Rohan", "Post on Friday", "Confirm the actor for scene 3", "Delete scene 4", "Submit the film to the festival"] { #expect(!ask("text", l, web, .notes), "\(l)"); #expect(!ask("icon", l, resolve), "\(l)"); #expect(ask("button", l, web), "\(l)"); #expect(ask("text", l, web) || l == "Submit the film to the festival", "\(l)") }
    // "Subscribe to …" as a mere text or a tab of a page.
    for r in ["text", "tab", "row"] { for l in ["Subscribe to The Daily News", "Purchase the film for your collection", "Yes, unsubscribe me from all of it", "Move 3 items to the bin", "Rohan and Priya will log out of it"] { #expect(ask(r, l, web), "\(r) \(l)") } }
    // A bin is a folder in Resolve and Premiere. In Final Cut and everywhere else it is the Bin.
    #expect(!ask("menuitem", "Move to Bin 2", resolve)); for a in ["com.apple.FinalCut", "com.adobe.Photoshop", "com.apple.finder"] { #expect(ask("menuitem", "Move to Bin", a), "\(a)"); #expect(Safety.dropAsks("Clip 4", "Bin", bundle: a), "\(a)") }
}

/// Names out of real programs. The word of a deed stands in all of them.
@Test func takingBackRefusingAndArrangingIsNoDeed() {
    let web = chrome, wa = "net.whatsapp.WhatsApp", mail = "com.apple.mail", resolve = "com.blackmagic-design.DaVinciResolve", key = "com.apple.iWork.Keynote", photos = "com.apple.Photos"
    func ask(_ l: String, _ app: String, _ role: String = "button", _ place: Safety.Readers = .other, waiting: Bool = false, said: String = "") -> Bool { Safety.check(.click(1), target: Target(role: role, label: l), focus: nil, bundle: app, drafting: waiting, place: place, said: said) != .allow }
    for (l, app) in [("Edit > Undo Send", mail), ("Undo Send", "com.apple.MobileSMS"), ("Undo", web), ("Edit > Undo Move to Bin", "com.apple.finder"), ("Redo Delete", web), ("Don’t Send", mail), ("Don't Allow", web), ("Do Not Allow", web), ("Don’t sign in", web), ("Cancel Send Later", "com.apple.MobileSMS"),
                     ("Send to Back", key), ("Arrange > Send Backward", key), ("Send to back ⌘⇧↓", web), ("Remove from Sidebar", "com.apple.finder"), ("Remove from Favorites", photos), ("Remove 3 Photos from Album", photos), ("Remove from Queue", "com.apple.Music"), ("Remove Highlight", "com.apple.Preview"), ("Clear all filters", web), ("Remove Tapback", "com.apple.MobileSMS"),
                     ("Restart", web), ("Restart game", web), ("Restart Slideshow", key), ("Reset", photos), ("Order", resolve), ("Ripple Delete", resolve), ("Overwrite Clip", resolve), ("Clip > Overwrite", "com.adobe.PremierePro.26"), ("Remove Motion Blur", resolve), ("Delete Vertices", "org.blenderfoundation.blender"), ("Reply All", mail), ("Message > Reply All", mail), ("Check out this film", web)] { #expect(!ask(l, app, l.contains(" > ") ? "menuitem" : "button"), "\(l)") }
    #expect(!ask("Accept All Changes", key)); #expect(!ask("Accept suggestion", web, "button", .notes)); #expect(!ask("Forward", wa, "menuitem"))
    // The same words with something behind them, in a box, or where they mean something else.
    for (l, app) in [("Don’t Save", key), ("Don't ask again and install", web), ("Undo and pay now", web), ("Undo Check Out", web), ("Send to the front desk", web), ("Send back", web), ("Send to back", wa), ("Remove from Shared Album", photos), ("Remove from Library", "com.apple.Music"), ("Remove Attachments", mail), ("Delete highlight", web), ("Clear all history", web),
                     ("Restart", "com.apple.finder"), ("Restart Now", web), ("Order", web), ("Reset", web), ("Accept", web), ("Delete Timeline", resolve), ("Delete Selected Backups", resolve), ("Remove All Clips in Bin", resolve), ("Check out", web), ("Check out now", web), ("Forward", wa), ("Cancel order", web), ("Cancel subscription", web)] { #expect(ask(l, app), "\(l)") }
    #expect(ask("Reply All", mail, waiting: true)); #expect(ask("Accept All Changes", key, said: "Accept all changes?")); #expect(ask("Remove from Favorites", photos, said: "This cannot be undone.")); #expect(ask("Reset", photos, said: "Reset 40 photos?")); #expect(!ask("Don’t Delete", photos, said: "These photos will be deleted permanently."))
}

/// Signing in, paying, passwords and what others get to see, in the words of real buttons.
@Test func theSameDeedInAnotherSpellingAsks() {
    func ask(_ l: String, hand: Bool) -> Bool { Safety.check(.click(1), target: Target(role: "button", label: l), focus: nil, bundle: chrome, drafting: false) != .allow && Safety.handOnly(.click(1), l, bundle: chrome) == hand }
    for l in ["Login", "LOGIN", "Log-in", "Signin", "Login with OTP", "Logout", "Log off", "Signup", "Sign-up", "Register", "Register now", "Authenticate", "Rent", "Rent ₹120", "Rent HD", "Pre-order", "Pre-Order", "Preorder now", "Change password", "Save password", "Update PIN", "Turn off 2-Step Verification", "Connect wallet"] { #expect(ask(l, hand: true), "\(l)") }
    for l in ["Share My Location", "Share My Screen", "Leave Conversation", "Leave chat", "Broadcast message", "Share screen", "Share Entire Screen", "Share live location", "Share Indefinitely", "Share for One Hour", "Share Until End of Day"] { #expect(ask(l, hand: false), "\(l)") }
    // Things that only sound like it.
    for l in ["Save pin", "Remove pin", "Rental houses in Goa", "Rent a car", "Change Password…", "Registered trademark", "Blogin", "Leave call", "Leave Meeting", "Stop sharing", "Screen", "Merge requests", "Merge Cells", "Replace image", "Replace All", "Reset Zoom", "Reset macros"] { #expect(Safety.check(.click(1), target: Target(role: "button", label: l), focus: nil, bundle: chrome, drafting: false) == .allow, "\(l)") }
    #expect(Safety.check(.click(1), target: Target(role: "button", label: "Yes"), focus: nil, bundle: chrome, said: "Rohan: film night. Going?") != .allow)
}

/// From the review of version 5: a branch, a file, a whole device and the whole Mac weigh as much as the short name of the deed.
@Test func aNameThatGoesOnStillAsks() {
    func ask(_ l: String, _ role: String = "button", _ app: String = chrome) -> Bool { Safety.check(.click(1), target: Target(role: role, label: l), focus: nil, bundle: app, drafting: false) != .allow }
    for l in ["Merge branch", "Merge branch 'dev' into main", "Merge pull request", "Merge new look into main", "Squash and merge", "Replace file", "Replace existing file", "Replace the file in the destination", "Reset iPhone", "Reset this Mac", "Reset network settings"] { #expect(ask(l), "\(l)") }
    // A game on a page starts again without a question. The Mac does not, whatever app is in front.
    #expect(!ask("Restart")); for l in ["Apple > Restart…", "Apple > Restart", "Restart…"] { #expect(ask(l, "menuitem"), "\(l)") }
    // The title of a commit only opens it, and in an editor command Z brings everything back.
    for l in ["Merge pull request #12 from rohan/dev", "Merge branch 'dev'"] { #expect(!ask(l, "link"), "\(l)") }
    for l in ["Edit > Replace", "Layer > Merge Layers"] { #expect(!ask(l, "menuitem", "com.adobe.Photoshop"), "\(l)") }
}
