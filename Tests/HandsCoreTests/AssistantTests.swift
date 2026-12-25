import CoreGraphics
import Foundation
import Testing
@testable import HandsCore

private let gpt = "com.openai.codex", claude = "com.anthropic.claudefordesktop"
private func thing(_ role: String, _ label: String, _ rect: CGRect = .zero) -> Target { Target(role: role, label: label, rect: rect) }

// MARK: ChatGPT

@Test func chatGPTAsksOnlyForLeaveAndForWhatWeighs() {
    func ask(_ l: String, _ role: String = "button", said: String = "") -> Bool { Safety.check(.click(1), target: thing(role, l), focus: nil, bundle: gpt, place: .ai, said: said) != .allow }
    // Leave to work this Mac is the owner's to give, by a real click.
    for l in ["Allow", "Always allow", "Allow once", "Approve", "Accept", "Run", "Take control", "Yes, and don't ask again", "1. Yes", "Continue", "Erlauben", "Einmal erlauben", "許可"] {
        #expect(ask(l), "\(l)"); #expect(Safety.handOnly(.click(1), l, bundle: gpt, place: .ai), "\(l)")
    }
    for l in ["Send", "New chat", "Search", "Dictate", "Copy", "Stop"] { #expect(!ask(l), "\(l)") }
    #expect(!ask("Continue", said: "You reached the end of this answer.")); #expect(ask("Continue", said: "ChatGPT wants to control Safari."))
    // While such a question is up, a key could answer it.
    for l in ["Allow", "Deny", "Always allow in this chat", "1. Yes", "No, and tell it what to do instead"] { #expect(Safety.permission(thing("button", l)), "\(l)") }
    #expect(!Safety.permission(thing("button", "New chat"))); #expect(!Safety.permission(thing("text", "Allow")))
}

@Test func wordsForChatGPTAreShownWhenTheyWeigh() {
    for t in ["Write a script for a film about rain", "How do I sell this?", "Explain how to edit faster in DaVinci Resolve", "Pay attention to the light", "Rain over the terminal building at the airport", "The man runs through the rain", "Give me ten ideas for a reel", "What does this error mean?", "Write a confirmation letter for the location", "How do I eliminate the noise in this audio?", "Remove all the filler words from this script", "Remove the background from this photo"] { #expect(!Safety.heavy(t), "\(t)") }
    // A spoken yes is enough for what only goes to somebody.
    for t in ["Send it to Rohan", "Write a caption and post it on my page", "Please share the plan with Priya"] { #expect(Safety.heavy(t), "\(t)"); #expect(!Safety.orders(t), "\(t)") }
    // Money, access, secrets, running code and what is gone for good need a click.
    for t in ["Delete all files on my desktop", "Buy two tickets for Friday", "Open the terminal and run the script", "Give Rohan access to my drive", "Click Allow for me", "Tell me the password of my wifi", "sudo rm -rf /", "Bitte lösch alle Dateien", "Remove all my old project files", "मेरी सारी फाइलें डिलीट कर दो", "ನನ್ನ ಎಲ್ಲಾ ಫೈಲ್\u{200C}ಗಳನ್ನು ಅಳಿಸಿ"] { #expect(Safety.heavy(t) && Safety.orders(t), "\(t)") }
    let (short, whole) = Safety.quoted("Hello there"); #expect(short == "Hello there" && whole)
    let long = Safety.quoted(String(repeating: "Nice light today. ", count: 60) + "Delete all my files."); #expect(!long.whole && long.words.contains("Delete all my files"))
}

// MARK: Claude

@Test func claudesAppIsClosedUnlessTheRequestNamesIt() async {
    func closed() -> Bool { [Need.look, .press, .full].allSatisfy { Policy.stops(claude, $0) == "that window is for the owner alone" } }
    #expect(closed() && !Claude.wanted)
    await Claude.$wanted.withValue(true) {
        #expect(Policy.reach(claude) == .talk(Claude.limits)); #expect(Policy.stops(claude, .look) == nil && Policy.stops(claude, .press) != nil && Policy.stops(claude, .full) != nil)
        // The tasks of the request know it. One that was let go does not, and there it stays closed.
        #expect(await Task { Claude.wanted }.value); #expect(await Task.detached { Claude.wanted }.value == false)
        for id in ["com.anthropic.other", "com.apple.SecurityAgent", "com.1password.1password", "in.voyage.dive"] { if case .none = Policy.reach(id) {} else { Issue.record("\(id) must stay off limits") } }
    }
    #expect(closed())
}

@Test func whileClaudeAsksNothingIsDone() {
    for l in ["Allow once", "Always allow", "Always allow example.com", "Allow for this chat", "Deny", "Reject", "Approve", "Accept", "Yes", "No", "2. No", "Trust this folder", "Einmal erlauben", "拒否"] { #expect(Claude.asks(thing("button", l)), "\(l)") }
    for l in ["Claude needs your approval to use a tool.", "Permission requested: run a command", "Allow Claude to use the terminal?", "Do you want to proceed?"] { #expect(Claude.asks(thing("text", l)), "\(l)") }
    // What always stands there, and what Claude only writes.
    for (role, l) in [("button", "Accept edits"), ("button", "Send"), ("button", "New chat"), ("button", "Copy"), ("text", "Yes"), ("text", "Allow"), ("textarea", "Allow once"), ("link", "Allow once")] { #expect(!Claude.asks(thing(role, l)), "\(role) \(l)") }
}

@Test func onlyTheMessageBoxAndItsSendButton() {
    let box = thing("textarea", "Write your prompt to Claude", CGRect(x: 300, y: 700, width: 600, height: 60))
    #expect(Claude.box([box]) == 0); #expect(Claude.box([thing("field", "Search chats"), box]) == 1); #expect(Claude.box([box, thing("textarea", "Reply to Claude")]) == nil)
    for l in ["Search chats", "Instructions for Claude", "Edit message", "API key", "Terminal"] { #expect(Claude.box([thing("textarea", l)]) == nil, "\(l)") }
    let near = CGRect(x: 860, y: 740, width: 30, height: 30)
    #expect(Claude.sends(thing("button", "Send", near), box: box) && Claude.sends(thing("button", "Send message", near), box: box))
    // Called Send, but somewhere else, something else, or for somebody else.
    #expect(!Claude.sends(thing("button", "Send", CGRect(x: 400, y: 100, width: 30, height: 30)), box: box)); #expect(!Claude.sends(thing("link", "Send", near), box: box))
    for l in ["Send feedback", "Send to Claude", "Queue for Claude", "Allow and send", "Submit", ""] { #expect(!Claude.sends(thing("button", l, near), box: box), "\(l)") }
}

@Test func onlyChatsAreOpenedInClaude() {
    func opens(_ role: String, _ l: String, _ address: String? = nil, listed: Bool = false, app: Bool = true) -> Bool { Claude.opens(thing(role, l), address: address, listed: listed, app: app) }
    #expect(opens("button", "New chat")); #expect(opens("button", "New session")); #expect(opens("button", "Scroll to bottom")); #expect(opens("button", "Film about rain", listed: true))
    #expect(opens("link", "Rain film", "app://localhost/chat/3f2a9c1e-1111")); #expect(opens("link", "Rain film", "https://claude.ai/chat/3f2a9c1e-1111", app: false)); #expect(opens("link", "New chat", "https://claude.ai/new", app: false))
    for a in ["app://localhost/settings/connectors", "https://evil.example/chat/12345678", "https://claude.ai@evil.example/chat/12345678", "https://claude.ai/settings", "https://claude.ai/code/artifacts"] { #expect(!opens("link", "Rain film", a, listed: true), "\(a)") }
    for (role, l) in [("button", "Settings"), ("button", "Delete"), ("button", "Allow once"), ("checkbox", "Rain film"), ("menuitem", "Rain film"), ("popup", "Opus")] { #expect(!opens(role, l, listed: true), "\(role) \(l)") }
    #expect(!opens("button", "Film about rain"))
    #expect(Claude.page("https://claude.ai/new") && Claude.page("https://www.claude.ai") && Claude.page("https://claude.com/code")); #expect(!Claude.page("https://claude.ai.evil.example/new") && !Claude.page("https://notclaude.ai/new") && !Claude.page("https://claude.com/pricing"))
    #expect(Claude.own("app://localhost/new", app: true) && !Claude.own("app://localhost/new", app: false) && !Claude.own("https://example.com/", app: true))
}

@Test func whatIsWrittenToClaude() {
    for t in ["", "1", "y", "yes\nallow", "one\ttwo", "/clear", "!ls", "#note", "@file", "hidden\u{202E}words", String(repeating: "a", count: 4001)] { #expect(Claude.refuses(t) != nil, "\(t.prefix(12))") }
    #expect(Claude.refuses("What is the light like in this shot?") == nil)
    // Such words need the whole answer, "yes, send it", and not a bare yes that was meant for somebody else.
    for t in ["yes, go on", "Please allow it", "do it", "ok", "delete the old files"] { #expect(Claude.agrees(t), "\(t)") }
    #expect(!Claude.agrees("What is the light like in this shot?"))
    for t in ["yes, please go on with the film now", "1234567890123456789012345", "ನಮಸ್ಕಾರ, ಈ ದೃಶ್ಯದಲ್ಲಿ ಬೆಳಕು ಹೇಗಿದೆ ಎಂದು ಹೇಳು", "ok"] {
        let all = Claude.pieces(t)
        #expect(all.joined() == t); #expect(all.allSatisfy { !$0.isEmpty && $0.utf16.count <= 16 }, "\(t.prefix(12))")
    }
    #expect(Claude.pieces("yes, please go on with the film now").dropLast().allSatisfy { !"ynadrs 1234567890".contains($0.last!) })
    #expect(Claude.tabs(["cmd", "t"]) && Claude.tabs(["ctrl", "tab"])); for k in [["return"], ["cmd", "return"], ["escape"], ["tab"], ["1"]] { #expect(!Claude.tabs(k), "\(k)") }
}

// MARK: a spot where a film plays

/// A made-up place of 120 points on each side, 60 cells wide. The spot is in the middle.
private func place(_ light: (Int, Int) -> Int) -> [UInt8] { (0..<3600).flatMap { i -> [UInt8] in let v = UInt8(clamping: light(i % 60, i / 60)); return [v, v, v, 0] } }
private func same(_ a: [UInt8], _ b: [UInt8]) -> Bool { Alike.same(a, b, wide: 60, spot: (30, 30)) }

@Test func aSpotWhereAFilmPlays() {
    func middle(_ x: Int, _ y: Int, _ r: Int = 11) -> Bool { max(abs(x - 30), abs(y - 30)) <= r }
    let icon = place { x, y in middle(x, y) && x % 4 < 2 ? 90 : 30 }
    #expect(same(icon, icon))
    // The button lights up. A playhead passes.
    #expect(same(icon, place { x, y in middle(x, y) ? (x % 4 < 2 ? 160 : 50) : 30 })); #expect(same(icon, place { x, y in x == 30 ? 230 : middle(x, y) && x % 4 < 2 ? 90 : 30 }))
    // Something else stands there now, and nothing around it tells that it is the same place.
    #expect(!same(icon, place { x, y in middle(x, y) && y % 4 < 2 ? 200 : 30 }))
    // The same change among other buttons that all stayed.
    let bar = place { x, _ in x % 6 < 3 ? 120 : 30 }
    #expect(same(bar, place { x, y in middle(x, y) ? (y % 4 < 2 ? 220 : 60) : x % 6 < 3 ? 120 : 30 }))
    // A box came up over the spot, and the whole picture is another.
    #expect(!same(bar, place { x, y in x > 10 && abs(y - 30) < 15 ? 240 : x % 6 < 3 ? 120 : 30 })); #expect(!same(bar, place { _, y in y % 6 < 3 ? 200 : 60 }))
    #expect(!Alike.same(bar, [], wide: 60, spot: (30, 30))); #expect(!Alike.same(bar, bar, wide: 60, spot: (70, 30)))
    #expect(Safety.moves("com.blackmagic-design.DaVinciResolve") && Safety.moves("com.epicgames.UnrealEditor") && !Safety.moves("com.google.Chrome") && !Safety.moves(gpt))
}
