import AppKit
import HandsCore

/// A step that could not be done here. Jarvis may find another way.
/// `rule` is set when a rule forbids it, so nobody looks for a way around: "app" or "page".
struct Miss: LocalizedError { let text: String, rule: String?; init(_ t: String, rule r: String? = nil) { text = t; rule = r }; var errorDescription: String? { text } }
/// Ends the whole run. Jarvis has to talk to the owner before it goes on.
struct Halt: LocalizedError { let text: String; init(_ t: String) { text = t }; var errorDescription: String? { text } }

/// The hands and eyes of Jarvis. They read the controls of an app by name and carry out one step at a time.
/// They have no brain, no microphone and no internet access.
/// The owner says yes once for the whole Mac, always sees when it looks or acts, and stops it by touching the mouse or keyboard.
/// The click, typing and by-name rules are adapted from OsmoDive's Engine.swift (MIT, see NOTICES.md).
@MainActor final class Hands: ObservableObject {
    /// What the sign under the notch says. Only this class sets it, so looking and acting never go unseen.
    enum Sign: Equatable { case none, looking(String), acting(String), playing(String), reacting(String), here, stopped(String) }
    @Published private(set) var sign: Sign = .none
    @Published private(set) var detail = ""
    /// Words from Jarvis for the quiet moments, such as "Pick one, or say it".
    @Published private(set) var note = ""
    @Published private(set) var question: String?
    /// How the question can be answered: by voice and with which words, or only by a click.
    enum Way: Equatable { case click, voice(String?) }
    @Published private(set) var way = Way.click
    @Published private(set) var icon: NSImage?
    /// While others may see this screen, for example in a call, the signs are only for the owner: they stay on the screen and are missing in every picture of it. Jarvis says so again and again as long as that lasts. When it stops saying so, the signs are ordinary ones again.
    @Published private(set) var hidden = false
    private var hiddenTill = ContinuousClock.now
    func bare() { if hidden, .now > hiddenTill { hidden = false } }
    @Published var paused = false { didSet { if paused { halt("the owner paused Jarvis") } } }
    /// The owner can switch the questions off by a click, until this app starts anew. It is not kept in a file, because any program could write it there.
    @Published var asks = true
    /// One yes for the whole Mac, given once by the owner's own click. They can take it back from the menu.
    @Published private(set) var allowed = UserDefaults.standard.bool(forKey: "allowed") { didSet { UserDefaults.standard.set(allowed, forKey: "allowed") } }

    /// True once the watch for the owner's own hand runs with the permission. Without it nothing may move.
    var ready = false

    let eyes = Eyes()
    private(set) var game: Play?
    private let screen = Screen(), apps = Apps()
    private var last: Shot?, places: [Place] = [], awake: Set<pid_t> = []
    private var working = false, job: Task<[String: Any], Error>?, stopped: String?, stoppedAt = ContinuousClock.now - .seconds(60)
    private var answer: Bool?, by = "click", asked = 0, came = ContinuousClock.now, spoke = -Double.infinity, talk = (old: -1.0, strict: false), grace = ContinuousClock.now, hand = Takeover(), dragged = Dragged(), fade: Task<Void, Never>?
    /// The app and time of the last click on a spot. Some apps do not tell macOS about their fields, so that click is how Jarvis got into one.
    private var tapped: (pid: pid_t, at: ContinuousClock.Instant)?
    /// The file in Finder that the last click with the right button was on. "Open" in the menu there means this one, also when others are chosen.
    private var aimed: String?
    /// The app and time of the last Tab. It can have put the cursor on a button, and not every app tells which.
    private var tabbed: (pid: pid_t, at: ContinuousClock.Instant)?
    private var ears: [Int: (quiet: Bool, hear: ([String: Any]) -> Void)] = [:], nextEar = 0, pushed = 0.0
    private var shown: Bool { ears.values.contains { !$0.quiet } }

    func allow(_ yes: Bool, by event: NSEvent?) { if !yes { allowed = false; halt("the owner took the permission back"); game?.finish("the owner took the permission back") } else if Self.byHand(event) { allowed = true } }

    // MARK: requests

    /// One request from Jarvis's line, one answer. `"claude": true` says that the owner's own wish names Claude, see `Claude.wanted`.
    func handle(_ q: [String: Any], _ peer: Peer? = nil) async -> [String: Any] {
        await Claude.$wanted.withValue(q["claude"] as? Bool == true) { await reply(q, peer) }
    }
    private func reply(_ q: [String: Any], _ peer: Peer?) async -> [String: Any] {
        let op = q["op"] as? String ?? ""
        if op == "hello" { return ["ok": true, "name": "Voyage Advance", "version": 5.1, "browsers": true, "quiet": true, "voice": true, "reflex": true, "ai": true, "hides": true, "hands": AXIsProcessTrusted() && ready, "eyes": Eyes.open, "allowed": allowed, "paused": paused] }
        if op == "private" { hiddenTill = .now + .seconds(60); let on = q["on"] as? Bool == true; if on != hidden { hidden = on }; return ["ok": true] }
        if op == "note" { note = String((q["text"] as? String ?? "").prefix(90)); return ["ok": true] }
        if paused { return ["error": "PAUSED", "why": "the owner paused Jarvis from the menu bar"] }
        let looks = ["see", "still"].contains(op)
        if looks ? !Eyes.open : !(AXIsProcessTrusted() && ready) {
            return ["error": "NOT READY", "why": "the owner still has to switch on Voyage Advance in System Settings > Privacy & Security > \(looks ? "Screen & System Audio Recording" : "Accessibility")"]
        }
        do {
            switch q["op"] as? String ?? "" {
            case "do": return try await run(q)
            case "react": return try await react(q, peer)
            case "still": return try await still(q)
            case "see": return try await see(q)
            case "scan": return try await scan(q)
            case "find": return try await find(q)
            case "rects": return try await rects(q)
            case "words":
                let f = try await target(q)
                let shot = await screen.scan(f)
                try seen(shot)
                // The whole page, also what is further down. Of pages about money or passwords only what stands on the screen.
                var whole = q["all"] as? Bool ?? false
                if whole { whole = await tells(f, shot?.page) }
                return ["ok": true, "app": f.name, "window": await screen.title(f), "words": await screen.words(f, typed: q["typed"] as? Bool ?? false, most: min(whole ? 4000 : 600, q["most"] as? Int ?? 200), whole: whole), "read": shot != nil, "all": whole]
            case "at": return try await at(q)
            case "focus":
                let f = try await front()
                guard let t = await screen.focus(f.pid) else { throw Miss("nothing has the cursor") }
                // Not on pages about money or passwords: what is selected there could be one.
                let fine = await tells(f, screen.page(f))
                return ["ok": true, "role": t.role, "label": t.label, "rect": Self.list(t.rect), "selected": fine ? await screen.selected(f.pid) ?? "" : ""]
            case "menus":
                let f = try await front()
                return ["ok": true, "app": f.name, "menus": await screen.menus(f.pid, browser: Policy.isBrowser(f.bundle))]
            case "windows":
                places = openWindows()
                return ["ok": true, "front": Front.current()?.name ?? "", "screens": screenFrames().map(Self.list),
                        "windows": places.map { ["app": $0.app, "rect": Self.list($0.rect), "pid": Int($0.pid), "title": $0.title] as [String: Any] }]
            case "anatomy":
                _ = try await front()
                guard let n = q["n"] as? Int, let shot = last, shot.items.indices.contains(n - 1), shot.targets[n - 1].role != "password" else { throw Miss("no such control") }
                try await access(shot.app, shot.bundle)     // the list can be older than this request
                return ["ok": true, "parts": await screen.anatomy(shot.items[n - 1].element)]
            default: throw Miss("I do not know that request")
            }
        } catch is CancellationError { return ["error": "STOPPED", "why": stopped ?? "the call was cancelled"] }
        catch let h as Halt { return ["error": "STOPPED", "why": h.text] }
        catch { return ["error": "FAILED", "why": error.localizedDescription, "rule": (error as? Miss)?.rule ?? ""] }
    }

    /// While this line stays open the sign stays up, and the owner's clicks, keys and pushes are passed on. Never which key, apart from Escape.
    /// A quiet line shows no sign, and so it only hears of Escape and of questions.
    func listen(quiet: Bool = false, _ ear: @escaping ([String: Any]) -> Void) -> Int { nextEar += 1; ears[nextEar] = (quiet, ear); if !quiet, sign == .none { sign = .here }; return nextEar }
    func unlisten(_ id: Int) { ears[id] = nil; if !shown { note = ""; if sign == .here { sign = .none } } }
    func tell(_ event: [String: Any]) {
        let small = ["esc", "question", "answered"].contains(event["ev"] as? String ?? "")
        for e in ears.values where small || !e.quiet { e.hear(event) }
    }

    static func list(_ r: CGRect) -> [Int] { r.isInfinite || r.isNull ? [] : [r.minX, r.minY, r.width, r.height].map { Int($0.rounded()) } }

    private func show(_ s: Sign, _ words: String = "", app pid: pid_t? = nil, keep ms: Int = 1800) {
        fade?.cancel(); sign = s; detail = String(words.prefix(90))
        if let pid { icon = NSRunningApplication(processIdentifier: pid)?.icon }
        fade = Task { [weak self] in
            try? await sleepMS(ms)
            guard !Task.isCancelled, let self, !self.working, self.question == nil else { return }
            self.sign = self.shown ? .here : .none; self.detail = ""
        }
    }

    // MARK: reading

    /// One yes covers the whole Mac. In some apps things can only be looked at or pressed, and some are never touched.
    private func access(_ name: String, _ bundle: String, _ need: Need = .look) async throws {
        if case .none(let why) = Policy.reach(bundle) { throw Halt("I do not touch \(name): \(why)") }
        try await permitted()
        if let why = Policy.stops(bundle, need) { throw Miss("in \(name) \(why)", rule: "app") }
    }
    private func permitted() async throws {
        guard !allowed else { return }
        try await free()
        // Another request may have asked the same meanwhile.
        guard !allowed else { return }
        guard try await ask("Let Jarvis see and use this Mac?", hand: true) else { throw Halt("the owner did not allow it") }
        allowed = true
    }

    private func front(_ need: Need = .look) async throws -> Front {
        for _ in 0..<25 where Front.current() == nil { try await sleepMS(20) }
        guard let f = Front.current() else { throw Miss("no app is in front") }
        try await access(f.name, f.bundle, need)
        return f
    }

    /// A page can need more care than the browser around it. Nothing is pressed or typed in a page about money or passwords, in whatever app it is open,
    /// nor in a browser page that nobody can name. Pass the pages around the very thing that gets the press or the keys.
    /// Claude's page has a narrow way of its own, see `claude`. `reading`: nothing is pressed or typed, so there it is a page like others.
    private func usable(_ pages: [Screen.Page]?, _ f: Front, reading: Bool = false) throws {
        let browser = Policy.isBrowser(f.bundle)
        if pages == nil, browser { throw Miss("I cannot tell which page this is, so I only look at it", rule: "page") }
        for p in pages ?? [] {
            guard let address = p.address, !address.isEmpty else { if browser { throw Miss("I cannot tell which page this is, so I only look at it", rule: "page") }; continue }
            if let why = Policy.handsOff(address, title: p.title) { throw Miss("I only look at this page, because \(why)", rule: "page") }
            if !reading, Claude.page(address) { throw Miss("in Claude \(Claude.limits)", rule: "page") }
        }
    }
    /// The pages around a spot. A busy page can leave macOS without an answer for a moment, so it is asked twice. Where notes and boards are, the page that fills the spot counts then.
    /// On every other site it stays unknown, because a frame of somebody else could lie there.
    private func pages(at p: CGPoint, _ f: Front) async throws -> [Screen.Page]? {
        func named(_ all: some Sequence<Screen.Page>) -> Bool { all.allSatisfy { $0.address?.isEmpty == false } }
        var found = await screen.pages(at: p)
        guard Policy.isBrowser(f.bundle), !(found.map { named($0) } ?? false) else { return found }
        try await sleepMS(60); found = await screen.pages(at: p)
        // The last one stands for the end of the chain. A frame further in that has no address stays a frame nobody can name.
        let inner = (found ?? []).dropLast()
        guard !(found.map { named($0) } ?? false), named(inner), await mine(p, f), let whole = await screen.page(f, around: p), Policy.place(whole.address ?? "") == .notes else { return found }
        return inner + [whole]
    }
    /// Whether a spot belongs to the app in front. Where macOS names nothing, the pile of windows tells.
    private func mine(_ p: CGPoint, _ f: Front) async -> Bool {
        if let owner = await screen.owner(p) { return owner == f.pid }
        guard let w = await screen.focused(f.pid), let r = await screen.place(w) else { return false }
        return onTop(f.pid, r, at: p)
    }
    /// Whether more than what stands on the screen may be told. Not of pages about money or passwords, wherever the cursor is: it can stand in the address bar.
    private func tells(_ f: Front, _ page: Screen.Page?) async -> Bool {
        guard let around = await keyed(f), !Policy.isBrowser(f.bundle) || page != nil else { return false }
        return (try? usable(around + [page].compactMap { $0 }, f, reading: true)) != nil
    }
    /// A page that shows passwords is not even read.
    private func seen(_ shot: Shot?) throws {
        if let p = shot?.page, Policy.holdsSecrets(p.address ?? "", title: p.title) { throw Halt("I do not look at this page: it holds passwords") }
    }

    /// The app in front, or another running app named in the request. Another app can be looked at, never acted on.
    private func target(_ q: [String: Any]) async throws -> Front {
        guard let name = (q["app"] as? String)?.searchKey, !name.isEmpty else { return try await front() }
        guard let a = NSWorkspace.shared.runningApplications.first(where: { $0.localizedName?.searchKey == name }) else { throw Miss("\(Prompt.quote(name, 40)) is not running") }
        try await access(a.localizedName ?? name, a.bundleIdentifier ?? "")
        return Front(pid: a.processIdentifier, name: a.localizedName ?? "App", bundle: a.bundleIdentifier ?? "")
    }

    private func look(_ f: Front, texts: Bool = false, budget: Int = 300, also: [String: String] = [:], most: Int = 260, deep: Bool = false) async throws -> Shot {
        if !working { show(.looking(f.name), app: f.pid) }
        let time = Duration.milliseconds(max(100, min(1500, budget)))
        var found = await screen.scan(f, budget: time, texts: texts, also: also, most: most, deep: deep)
        // Browser-based apps build their control list only when asked, and need a moment for it.
        if !awake.contains(f.pid), found?.hasPage != true || Screen.isBrowser(f.bundle) || !f.bundle.hasPrefix("com.apple.") {
            await screen.prepare(f.pid, f.bundle)
            for n in 0..<15 where found?.hasPage != true {
                if n == 5, !f.bundle.hasPrefix("com.apple.") { await screen.prepare(f.pid, f.bundle, force: true) }
                try await sleepMS(200); found = await screen.scan(f, budget: time, texts: texts, also: also, most: most, deep: deep)
            }
            awake.insert(f.pid)
        }
        guard let found else { throw Miss("\(f.name) has no window I can read") }
        try seen(found)
        return found
    }

    private func scan(_ q: [String: Any]) async throws -> [String: Any] {
        let f = try await target(q), texts = q["texts"] as? Bool ?? false, budget = q["budget"] as? Int ?? 300, also = q["also"] as? [String: String] ?? [:]
        var shot = try await look(f, texts: texts, budget: budget, also: also)
        // After a step: wait until two reads agree, nine at most.
        if q["still"] as? Bool == true {
            for _ in 0..<8 {
                try await sleepMS(70)
                let g = q["app"] == nil ? try await front() : f, now = try await look(g, texts: texts, budget: budget, also: also)
                let same = now.pid == shot.pid && now.targets == shot.targets && !now.items.isEmpty
                shot = now
                if same { break }
            }
        }
        last = shot
        return await report(shot)
    }

    private func report(_ shot: Shot) async -> [String: Any] {
        ["ok": true, "app": shot.app, "bundle": shot.bundle, "pid": Int(shot.pid), "url": shot.page?.address ?? "", "window": Self.list(shot.window), "title": await screen.title(Front(pid: shot.pid, name: "", bundle: shot.bundle, window: shot.win)),
         "complete": shot.complete, "ms": Int(shot.ms), "items": shot.targets.enumerated().map { item($0.offset, $0.element) }]
    }
    private func item(_ i: Int, _ t: Target) -> [String: Any] {
        var d: [String: Any] = ["n": i + 1, "role": t.role, "label": t.label, "rect": Self.list(t.rect)]
        if let on = t.checked { d["on"] = on }
        return d
    }

    /// Waits for the one thing with this name, standing still for two reads.
    private func find(_ q: [String: Any]) async throws -> [String: Any] {
        guard let name = q["name"] as? String, !name.trimmed.isEmpty else { throw Miss("no name given") }
        let typing = q["typing"] as? Bool ?? false, texts = q["texts"] as? Bool ?? false, wait = Duration.milliseconds(max(0, min(8000, q["wait"] as? Int ?? 3000)))
        let began = ContinuousClock.now
        var before: Target?, several = 0
        repeat {
            let shot = try await look(try await target(q), texts: texts)
            // Controls come first. Plain words and pictures count only when no control has the name.
            let controls = shot.targets.enumerated().filter { !["text", "icon"].contains($0.element.role) }.map(\.offset), count = controls.count
            let head = Array(shot.targets.prefix(count)), rows = Array(shot.rows.prefix(count))
            var i = Step.find(name, in: head, typing: typing, rows: rows)
            if i == nil, !typing, !Step.several(name, in: head, typing: false, rows: rows) { i = Self.plain(name, shot.targets, from: count) }
            if let i {
                last = shot
                if before == shot.targets[i] { var d = item(i, shot.targets[i]); d["ok"] = true; d["app"] = shot.app; d["window"] = Self.list(shot.window); return d }
                before = shot.targets[i]; several = 0
            } else {
                before = nil
                several = Step.several(name, in: head, typing: typing, rows: rows) ? several + 1 : 0
                if several > 6 { last = shot; throw Miss("more than one control is named \(Prompt.quote(name, 40)), so use its number") }
            }
            try await sleepMS(50)
        } while began.duration(to: .now) < wait || before != nil
        throw Miss("nothing named \(Prompt.quote(name, 40)) is on screen")
    }
    /// A picture and its caption often share a name: the picture wins, as that is what opens.
    private static func plain(_ name: String, _ all: [Target], from: Int) -> Int? {
        let want = Router.key(name), pool = all.indices.dropFirst(from)
        guard !want.isEmpty else { return nil }
        for fits in [{ (s: String) in s == want }, { (s: String) in s.hasPrefix(want) }, { (s: String) in want.count > 5 && s.contains(want) }] {
            let hits = pool.filter { fits(Router.key(all[$0].label)) }
            if let icon = hits.first(where: { all[$0].role == "icon" }) { return icon }
            if let first = hits.first { return first }
        }
        return nil
    }

    /// Where things of the last list are now, so a drawing can follow them.
    private func rects(_ q: [String: Any]) async throws -> [String: Any] {
        guard let shot = last else { throw Miss("look first") }
        let same = Front.current()?.pid == shot.pid
        if same { try await access(shot.app, shot.bundle) }
        let wanted = (q["n"] as? [Int] ?? []).filter { shot.items.indices.contains($0 - 1) }.prefix(150)
        let now = same ? await screen.rects(wanted.map { shot.items[$0 - 1] }) : []
        return ["ok": true, "front": same, "rects": now.map { $0.map(Self.list) ?? [] }, "n": Array(wanted)]
    }

    /// What is under the owner's pointer, for "what is this?".
    private func at(_ q: [String: Any]) async throws -> [String: Any] {
        let given = q["at"] as? [Double], p = given.flatMap { $0.count == 2 ? CGPoint(x: $0[0], y: $0[1]) : nil } ?? Input.pointer
        guard let pid = await screen.owner(p), let a = NSRunningApplication(processIdentifier: pid) else { throw Miss("nothing is there") }
        let name = a.localizedName ?? "App"
        try await access(name, a.bundleIdentifier ?? "")
        show(.looking(name), app: pid)
        if let pages = await screen.pages(at: p), pages.contains(where: { Policy.holdsSecrets($0.address ?? "", title: $0.title) }) { throw Halt("I do not look at this page: it holds passwords") }
        guard let s = await screen.at(p) else { throw Miss("nothing is there") }
        return ["ok": true, "app": name, "at": [Int(p.x), Int(p.y)], "role": s.role, "label": s.label, "help": s.help, "rect": Self.list(s.rect)]
    }

    // MARK: seeing

    /// A picture of the whole screen or a part of it, saved for Jarvis only and removed again soon after.
    private func see(_ q: [String: Any]) async throws -> [String: Any] {
        let f = Front.current(), name = f?.name ?? "the screen", alone = q["window"] as? Bool == true
        // A picture of Claude's window alone is a look into Claude.
        if alone, let f, Claude.app(f.bundle) { try await access(f.name, f.bundle) }
        try await permitted()
        if let f, Policy.isBrowser(f.bundle), let p = await screen.page(f), Policy.holdsSecrets(p.address ?? "", title: p.title) { throw Halt("I do not look at this page: it holds passwords") }
        if !working { show(.looking(alone ? name : "your screen"), app: f?.pid) }
        var area = (q["area"] as? [Double]).flatMap { $0.count == 4 ? CGRect(x: $0[0], y: $0[1], width: $0[2], height: $0[3]) : nil }
        var only: pid_t?
        if alone, let f, let w = await screen.focused(f.pid), let r = await screen.place(w) { area = r; only = f.pid }
        let read = q["texts"] as? Bool ?? false, scale = max(0.25, min(2, q["scale"] as? Double ?? 1))
        let p = try await eyes.look(area, scale: read ? 2 : scale, marks: q["marks"] as? Bool ?? false, only: only)
        let file = try await eyes.save(p, scale: scale), words = read ? await Eyes.words(p) : []
        let at = Input.pointer
        return ["ok": true, "id": p.id, "file": file.path, "area": Self.list(p.area), "scale": scale, "t": p.at, "ms": Int((ProcessInfo.processInfo.systemUptime - p.at) * 1000), "front": name,
                "pointer": [Int(at.x), Int(at.y)], "texts": words.map { ["text": $0.text, "rect": Self.list($0.rect)] as [String: Any] }]
    }

    /// Whether the window in front came to rest after a step, see Still.swift. The live eyes stay open for a while after it.
    private lazy var motion = Motion { [weak self] in self.map { $0.allowed && !$0.paused } ?? false }
    private func still(_ q: [String: Any]) async throws -> [String: Any] {
        let f = try await front(), now = ProcessInfo.processInfo.systemUptime
        if !working { show(.looking(f.name), app: f.pid) }
        func part(_ key: String, _ other: Double, _ most: Double) -> Double { max(0, min(most, q[key] as? Double ?? other)) / 1000 }
        return try await motion.rest(f, since: min(now, q["since"] as? Double ?? now), quiet: part("quiet", 150, 2000), first: part("first", 500, 5000), most: part("most", 2600, 10000)) { [screen] in Policy.isBrowser($0.bundle) ? await screen.loading($0) : false }
    }

    /// Starts a game: Jarvis's quick rules get frames of the window in front and send keys back. The owner can play too, only Escape stops it.
    func play(_ q: [String: Any], _ peer: Peer) async throws -> Play {
        guard AXIsProcessTrusted(), ready, Eyes.open, !paused else { throw Miss("Voyage Advance is not switched on yet, or it is paused") }
        guard game == nil, !reacting else { throw Miss("a game is already going") }
        let f = try await front(.full)
        guard let w = await screen.focused(f.pid), let r = await screen.place(w) else { throw Miss("\(f.name) has no window") }
        try await usable(keyed(f), f)
        let start = await screen.page(f)?.address
        if let why = Game.stops(f.bundle, start) { throw Miss("I do not play there, because \(why)", rule: "page") }
        let g = try await Play(peer, pid: f.pid, area: r, width: max(120, min(1280, q["width"] as? Int ?? 480)), fps: max(5, min(120, q["fps"] as? Int ?? 60)))
        game = g
        show(.playing(f.name), "Escape stops me", app: f.pid)
        let end = ContinuousClock.now + .seconds(max(5, min(900, q["seconds"] as? Int ?? 180)))
        Task { [weak self] in
            // Away from the game nothing is pressed. A text field with the cursor, such as a chat, counts as away.
            for n in 0... {
                guard g.live, let self else { break }
                if ContinuousClock.now > end { g.finish("the time for this game is over") }
                if self.paused { g.finish("the owner paused Jarvis") }
                let here = Front.current()?.pid == f.pid, field = here ? await self.screen.focus(f.pid) : nil
                // Space presses the button that has the cursor.
                g.away = !here || field?.isField == true || field?.role == "password" || field.map { !Game.hands(off: [$0]).isEmpty } == true
                // Twice a second: is it still the same page, and is there something in it that sends, buys or deletes?
                if here, n % 8 == 0 {
                    let page = await self.screen.page(f)?.address
                    if Scene.place(page ?? "") != Scene.place(start ?? "") { g.finish("another page is open now") }
                    g.hot = Game.hands(off: await self.screen.scan(f, budget: .milliseconds(100))?.targets ?? [])
                }
                try? await sleepMS(60)
            }
            self?.game = nil
            self?.show(.stopped(g.why), keep: 1600)
        }
        return g
    }

    /// The reflex: whatever looks like the thing at one place of the last picture is pressed as soon as it shows up, see Reaction.swift. All that stops a step stops this too.
    private var reacting = false
    private func react(_ q: [String: Any], _ peer: Peer?) async throws -> [String: Any] {
        guard let peer, let x = q["x"] as? Double, let y = q["y"] as? Double, let what = (q["what"] as? String)?.trimmed, !what.isEmpty else { throw Miss("say what to press and where it is") }
        guard Eyes.open else { return ["error": "NOT READY", "why": "the owner still has to switch on Voyage Advance in System Settings > Privacy & Security > Screen & System Audio Recording"] }
        for _ in 0..<150 where working && !reacting { try await sleepMS(20) }
        guard !working, game == nil else { return ["error": "BUSY", "why": game == nil ? "another step is still going" : "a game is going"] }
        // It never asks on the way, so the yes for this Mac has to be there already.
        guard allowed else { throw Halt("the owner did not allow it") }
        if stoppedAt.duration(to: .now) < .seconds(2) { throw Halt("the owner took over a moment ago") }
        working = true; reacting = true; stopped = nil; hand = Takeover()
        grace = .now + .milliseconds(max(0, min(1500, q["grace"] as? Int ?? 0)))
        let job = Task { () -> [String: Any] in
            let f = try await front(.full), p = CGPoint(x: x, y: y)
            if Policy.alwaysAsks(f.bundle) { throw Miss("in \(f.name) I press nothing by myself", rule: "app") }
            guard let seen = eyes.last, seen.area.contains(p) else { throw Miss("take a picture of that place first") }
            guard ProcessInfo.processInfo.systemUptime - seen.at < 90 else { throw Miss("the last picture is too old, so look again") }
            guard seen.front == f.pid else { throw Miss("another app was in front in the last picture, so look again") }
            guard let thing = await Task.detached(operation: { Dots.of(seen.image) { Spots.learn($0, at: p, area: seen.area) } ?? nil }).value else { throw Miss("I cannot tell that thing from what is around it") }
            // A browser has to say which page the thing is in. It builds its list of things only when asked, which can take a moment.
            let web = Policy.isBrowser(f.bundle)
            await screen.prepare(f.pid, f.bundle)
            var below = await screen.below(p)
            for _ in 0..<20 where below == nil || (web && below?.pages.last?.address == nil) { try await sleepMS(50); below = await screen.below(p) }
            guard let w = await screen.focused(f.pid), let window = await screen.place(w), let under = below, under.owner == f.pid else { throw Miss("that place does not belong to the window in front") }
            // Judged once like any click on a spot, by all its names, only that a question ends it. Before each press what macOS says is judged again, and the window and the page have to be these.
            for pages in [under.pages, [await screen.page(f)].compactMap { $0 }] { if let why = barred(pages, f) { throw Miss(why, rule: "page") } }
            let place = await readers(f), words = await waiting(f)
            if let why = await Reflex.refuses(called(p, what, f) + under.names, bundle: f.bundle, drafting: words, place: place, said: { [screen] in await screen.around(at: p, $0) }) { throw Miss("I do not press that by myself: \(why)", rule: "page") }
            // In a browser only the page itself counts, never the bar above it.
            var area = window
            if let page = under.page { area = area.intersection(page) }
            if let a = q["area"] as? [Double], a.count == 4 { area = area.intersection(CGRect(x: a[0], y: a[1], width: a[2], height: a[3])) }
            guard !area.isNull, area.width > 8, area.height > 8 else { throw Miss("that part is not in the window in front") }
            let rules = Reaction.Rules(free: { self.stopped == nil && !self.paused && self.allowed && self.ready && self.question == nil && Front.current()?.pid == f.pid },
                                       barred: { self.barred($0, f) }, drafting: { await self.waiting(f) }, place: place)
            let r = try await Reaction(peer, f, what, look: thing.look, area: area, first: under, window: w, words: words, rules: rules)
            do { try same(f) } catch { r.close(); throw error }     // a stream that nobody uses must not stay open
            show(.reacting(f.name), "", app: f.pid)
            let was = Input.pointer
            var end = await r.run(seconds: max(1, min(180, q["seconds"] as? Double ?? 60)), most: Int(max(0, min(9999, q["most"] as? Double ?? 0))), asked: CGPoint(x: thing.rect.midX, y: thing.rect.midY))
            // The pointer goes back to where it was, also after Escape, but never when the owner has a hand on the mouse.
            if was != Input.pointer, !["the owner moved the mouse", "the owner clicked"].contains(stopped) { await Task.detached { try? await sleepMS(45) }.value; Input.put(was) }
            let why = stopped ?? end["end"] as? String ?? ""
            end["end"] = why.isEmpty ? "Jarvis ended it" : why
            show(.stopped(end["end"] as? String ?? ""), keep: 1600)
            return end
        }
        self.job = job
        defer { working = false; reacting = false; self.job = nil }
        return try await withTaskCancellationHandler { try await job.value } onCancel: { job.cancel() }
    }

    /// Why nothing is pressed by itself on these pages, or in this app when there are none.
    private func barred(_ pages: [Screen.Page], _ f: Front) -> String? {
        do { try usable(pages, f) } catch { return error.localizedDescription }
        return Reflex.stops(f.bundle, pages: pages.map(\.address)).map { "I press nothing by myself there, because \($0)" }
    }

    // MARK: acting

    private func run(_ q: [String: Any]) async throws -> [String: Any] {
        guard let line = q["step"] as? String, let c = Command.parse(line) else { throw Miss("I cannot read this step") }
        for _ in 0..<150 where working && !reacting { try await sleepMS(20) }
        guard !working else { return ["error": "BUSY", "why": reacting ? "Jarvis is clicking by itself right now" : "another step is still going"] }
        guard game == nil else { return ["error": "BUSY", "why": "a game is going"] }
        if stoppedAt.duration(to: .now) < .seconds(2) { throw Halt("the owner took over a moment ago") }
        working = true; stopped = nil; hand = Takeover()
        // Jarvis can only make a spoken yes harder: which words were heard before, and that its owner is talking with somebody else.
        talk = (q["heard"] as? Double ?? -1, q["strict"] as? Bool ?? false)
        // Right after the owner clicked something for Jarvis, their hand is still moving.
        grace = .now + .milliseconds(max(0, min(1500, q["grace"] as? Int ?? 0)))
        let back = q["back"] as? Bool ?? true, job = Task { try await self.act(c, line, back: back) }
        self.job = job
        defer { working = false; self.job = nil; show(stopped == nil ? sign : .stopped(stopped!), detail, keep: 1600) }
        return try await withTaskCancellationHandler { try await job.value } onCancel: { job.cancel() }
    }

    func halt(_ why: String) {
        guard working else { return }
        stopped = why; stoppedAt = .now
        job?.cancel()
    }

    private func same(_ f: Front) throws {
        try Task.checkCancellation()
        guard Front.current()?.pid == f.pid else { throw Miss("the app in front changed") }
    }

    /// The control a line means, by its number in the last list, checked against the name in the line.
    private func pick(_ n: Int, _ named: String, _ need: Need) async throws -> (Shot, Int) {
        guard let shot = last, shot.items.indices.contains(n - 1) else { throw Miss("control \(n) is not on the last list, so look first") }
        guard try await front(need).pid == shot.pid else { throw Miss("another app is in front now") }
        guard Step.names(named, shot.targets[n - 1], among: shot.targets) else { throw Miss("control \(n) does not have that name") }
        return (shot, n - 1)
    }

    private func did(_ words: String, _ r: CGRect? = nil) -> [String: Any] { ["ok": true, "did": words, "rect": r.map(Self.list) ?? []] }

    private func act(_ c: Command.Parsed, _ line: String, back: Bool) async throws -> [String: Any] {
        if let done = try await claude(c, line) { return done }
        switch c.command {
        case .step(.click(let n)):
            var (shot, i) = try await pick(n, c.named, .press)
            // A click on a list row often only selects it. The link in it of the same name is what opens the thing.
            // To choose it together with others the row itself is meant.
            if c.hold == nil, let inner = Step.opener(i, in: shot.targets, rows: shot.rows) { i = inner }
            return try await press(shot, i, hold: c.hold, back: back)
        case .double(let n): let (shot, i) = try await pick(n, c.named, .full); return try await press(shot, i, count: 2, back: back)
        case .right(let n): let (shot, i) = try await pick(n, c.named, .full); return try await press(shot, i, right: true, back: false)
        case .hover(let n):
            let (shot, i) = try await pick(n, c.named, .look)
            guard let r = await screen.rects([shot.items[i]])[0] else { throw Miss("that control is gone") }
            show(.acting(shot.app), "Hovering", app: shot.pid)
            try Input.move(CGPoint(x: r.midX, y: r.midY))
            return did("moved the pointer onto \(Prompt.quote(shot.targets[i].label, 50))", r)
        case .drag(let a, let b):
            let (shot, i) = try await pick(a, c.named, .full), (_, j) = try await pick(b, c.other, .full), f = try await front(.full)
            let from = shot.targets[i], to = shot.targets[j]
            for k in [i, j] { try await usable(screen.pages(shot.items[k].element), f) }
            try await drop([from.label], to.label, f)
            for k in [i, j] { try await usable(screen.pages(shot.items[k].element), f) }
            guard let r = await screen.again(shot.items[i], files: shot.files), let s = await screen.again(shot.items[j], files: shot.files), r.label == from.label, s.label == to.label else { throw Miss("something moved, so look again") }
            let way = await way(from.label, CGPoint(x: r.rect.midX, y: r.rect.midY), CGPoint(x: s.rect.midX, y: s.rect.midY), c.hold, f)
            try same(f); show(.acting(f.name), "Dragging \(from.label)", app: f.pid)
            let was = Input.pointer
            try await Input.drag(way, hold: c.hold) { try self.same(f) }
            if back { try await sleepMS(40); Input.put(was) }
            return did("dragged \(Prompt.quote(from.label, 50)) to \(Prompt.quote(to.label, 50))", s.rect)
        case .menu(let path):
            let f = try await front(.full)
            func find() async throws -> (AXUIElement, [String]) {
                switch await screen.menu(f.pid, path) {
                case .missing(let name, let names): throw Miss("no menu item \(Prompt.quote(name, 40)). There is: \(names.prefix(40).map { Prompt.quote($0, 40) }.joined(separator: ", "))")
                case .off(let name): throw Miss("\(Prompt.quote(name, 40)) is greyed out right now")
                case .found(let node, let names): return (node, names)
                }
            }
            // What counts is what the menu says, not the short name that found it.
            let names = try await find().1, whole = names.joined(separator: " > "), fills = Safety.fills(whole)
            // Most menus work on the app itself. These put something into the page.
            if fills { try await usable(keyed(f), f) }
            try await gate(.click(1), Target(role: "menuitem", label: whole), nil, f)
            let (node, now) = try await find()
            guard now == names else { throw Miss("that menu changed, so look again") }
            if fills { try await usable(keyed(f), f); await writing(f) }
            try same(f); show(.acting(f.name), "Choosing \(names.joined(separator: " › "))", app: f.pid)
            guard await screen.press(node) != .no else { throw Miss("\(Prompt.quote(names.last ?? "", 40)) did not take the press") }
            return did("chose \(whole)")
        case .tap(let x, let y, let count, let right, let what):
            let p = CGPoint(x: x, y: y), f = try await front(count == 1 && !right ? .press : .full)
            try await usable(pages(at: p, f), f)
            // After a question the spot is looked at once more.
            let seen = eyes.last, file = f.bundle == "com.apple.finder" ? await screen.file(at: p) : nil
            if right { aimed = file }
            let opened = count == 2 && !right ? try await starts(f, when: true, file ?? what) : false
            if try await spot(p, what, f, right: right, free: opened) || opened { guard let seen, try await eyes.same(p, as: seen), await mine(p, f) else { throw Miss("that spot looks different now, so look again") } }
            try await usable(pages(at: p, f), f)
            let was = Input.pointer
            try same(f); show(.acting(f.name), "\(right ? "Right-clicking" : count == 2 ? "Opening" : "Clicking") \(what)", app: f.pid)
            try Input.click(p, count: count, right: right, hold: c.hold)
            tapped = (f.pid, .now)
            if back, !right { try await sleepMS(45); if !Task.isCancelled { Input.put(was) } }
            return did("\(right ? "right-clicked" : count == 2 ? "double-clicked" : "clicked") \(Prompt.quote(what, 50)) at \(Int(x)), \(Int(y))", CGRect(x: x - 14, y: y - 14, width: 28, height: 28))
        case .swipe(let x, let y, let x2, let y2, let what):
            let a = CGPoint(x: x, y: y), b = CGPoint(x: x2, y: y2), f = try await front(.full), seen = eyes.last
            for p in [a, b] { try await usable(pages(at: p, f), f) }
            try await spot(a, what, f, right: false, free: true)
            guard await mine(b, f) else { throw Miss("the end of that drag is outside \(f.name)") }
            // The name of the start comes from Claude, so what macOS and the picture say about it counts as well: "slide to pay".
            let own = await screen.at(a)?.label ?? "", seenThere = await eyes.text(at: a) ?? ""
            var end = await screen.at(b)?.label ?? ""; if end.isEmpty { end = await eyes.text(at: b) ?? "" }
            if try await drop([what, own, seenThere], end, f) { guard let seen, try await eyes.same(a, as: seen), await mine(a, f), await mine(b, f) else { throw Miss("that spot looks different now, so look again") } }
            let way = await way(what, a, b, c.hold, f)
            for p in [a, b] { try await usable(pages(at: p, f), f) }
            let was = Input.pointer
            try same(f); show(.acting(f.name), "Dragging \(what)", app: f.pid)
            try await Input.drag(way, hold: c.hold) { try self.same(f) }
            if back { try await sleepMS(40); Input.put(was) }
            return did("dragged \(Prompt.quote(what, 50))", CGRect(x: x2 - 14, y: y2 - 14, width: 28, height: 28))
        case .minimize(let all):
            guard all else {
                let f = try await front()
                show(.acting(f.name), "Minimising the window", app: f.pid)
                guard await screen.minimize(f, all: false) > 0 else { throw Miss("that window cannot be minimised") }
                return did("minimised the \(f.name) window")
            }
            try await permitted()
            show(.acting("your windows"), "Minimising all")
            var n = 0, names: [String] = []
            for a in NSWorkspace.shared.runningApplications where a.activationPolicy == .regular && !a.isHidden {
                if Policy.stops(a.bundleIdentifier ?? "", .look) != nil || Claude.app(a.bundleIdentifier ?? "") { continue }
                try Task.checkCancellation()
                let k = await screen.minimize(Front(pid: a.processIdentifier, name: a.localizedName ?? "App", bundle: a.bundleIdentifier ?? ""), all: true)
                if k > 0 { n += k; names.append(a.localizedName ?? "App") }
            }
            return did("minimised \(n) windows: \(names.joined(separator: ", "))")
        case .media(let key):
            try await permitted()
            show(.acting("your Mac"), key.capitalized)
            try Input.media(Command.medias[key]!)
            return did("pressed the \(key) key")
        case .place(let how):
            let f = try await front()
            guard let win = await screen.focused(f.pid), let now = await screen.place(win) else { throw Miss("\(f.name) has no window") }
            show(.acting(f.name), "Moving the window", app: f.pid)
            let area = Self.area(for: now), half = CGSize(width: area.width / 2, height: area.height), flat = CGSize(width: area.width, height: area.height / 2)
            let goal: CGRect = switch how {
            case "left": CGRect(origin: area.origin, size: half)
            case "right": CGRect(origin: CGPoint(x: area.midX, y: area.minY), size: half)
            case "top": CGRect(origin: area.origin, size: flat)
            case "bottom": CGRect(origin: CGPoint(x: area.minX, y: area.midY), size: flat)
            case "center": CGRect(x: area.midX - min(now.width, area.width) / 2, y: area.midY - min(now.height, area.height) / 2, width: min(now.width, area.width), height: min(now.height, area.height))
            default: area
            }
            guard let r = await screen.put(f, goal) else { throw Miss("that window cannot be moved") }
            return did("put \(f.name) \(how)", r)
        case .step(.type(let n, let text)):
            let f = try await front(.full)
            if let n {
                let t = Command.fieldName(line).map { "click \(n) \($0)" } ?? "click \(n)", (shot, i) = try await pick(n, t, .full)
                if await screen.focus(f.pid) != shot.targets[i] {
                    _ = try await press(shot, i, back: back)
                    for _ in 0..<25 { if await screen.focus(f.pid)?.role == shot.targets[i].role { break }; try await sleepMS(15) }
                }
            }
            // A field that was just opened, as in a new note, may need a moment to take the cursor.
            var focus = await screen.focus(f.pid)
            for _ in 0..<20 where !(focus?.isField == true || focus?.role == "password") { try await sleepMS(30); focus = await screen.focus(f.pid) }
            let sure = focus?.isField == true || focus?.role == "password"
            guard sure || (tapped?.pid == f.pid && tapped!.at.duration(to: .now) < .seconds(20)) else { throw Miss("no text field has the cursor") }
            try await usable(keyed(f), f)
            try await gate(.type(nil, text), nil, focus, f)
            // A question may have been answered in between, and a page can move the cursor by itself: the keys must still go where they were meant to.
            try await keysGo(to: f); try await usable(keyed(f), f)
            if sure { let now = await screen.focus(f.pid); guard now?.role == focus?.role, now?.label == focus?.label else { throw Miss("the cursor went somewhere else, so I typed nothing") } }
            try same(f)
            show(.acting(f.name), "Typing", app: f.pid)
            if await screen.oldSearch(f.pid) { try Input.key(["cmd", "a"]); try await sleepMS(30) }
            if focus.map(Safety.looksUp) != true { await writing(f, text) }
            try await Input.type(text) { try self.same(f) }
            return did(sure ? "typed \(text.count) characters" : "typed \(text.count) characters, but \(f.name) does not say where they went, so look", focus?.rect)
        case .step(.key(let keys)):
            let f = try await front(), easy = Safety.harmless(keys, bundle: f.bundle), focus = await screen.focus(f.pid)
            try await access(f.name, f.bundle, easy ? .press : .full)
            if !easy, !Safety.leaves(keys) { try await usable(keyed(f), f) }
            // One press, one question.
            var said = try await starts(f, when: keys == ["cmd", "o"] || keys == ["cmd", "down"]), box = ""
            // The name of the menu command behind the keys tells what they do.
            if !said, !easy, !Safety.leaves(keys), keys.contains(where: { ["cmd", "ctrl", "option"].contains($0) }), let name = await screen.command(f.pid, browser: Policy.isBrowser(f.bundle), keys) { said = try await gate(.click(1), Target(role: "menuitem", label: name), nil, f, tells: name.hasSuffix(" > Send")) }
            if !said, !easy, Choice.presses(keys, focus) {
                // Return and space choose what is marked in an open menu, and in a box a key presses one of the buttons.
                if ["return", "space"].contains(Keys.same(keys).last ?? ""), let marked = await screen.marked(f.pid) { for m in marked where !said { said = try await gate(.click(1), Target(role: "menuitem", label: m), nil, f) } }
                else if let c = await screen.choice(f) {
                    box = focus.map { c.said(to: $0.label) } ?? ""
                    for b in c.pressed(by: keys, focus: focus) where !said { said = try await gate(.click(1), Target(role: "button", label: b), nil, f, said: c.said(to: b)) }
                }
            }
            // A space right after a Tab can press a button that nobody can name.
            if !said, keys.last == "space", tabbed?.pid == f.pid, tabbed!.at.duration(to: .now) < .seconds(60), focus.map({ !$0.isField && $0.label.isEmpty }) ?? true { said = try await gate(.click(1), Target(role: "button", label: ""), nil, f) }
            // In a box that asks whether to save, command D means "Don't Save".
            if !said, keys == ["cmd", "d"] || keys == ["cmd", "delete"], await screen.asksToSave(f.pid) { said = try await gate(.click(1), Target(role: "button", label: "Don’t Save"), nil, f) }
            if !said { said = try await gate(.key(keys), nil, focus, f, tells: Keys.same(keys) == ["return"] && focus.map(Safety.body) == true, said: box) }
            try await keysGo(to: f)
            if !easy, !Safety.leaves(keys) { try await usable(keyed(f), f) }
            if said { let now = await screen.focus(f.pid); guard now?.role == focus?.role, now?.label == focus?.label else { throw Miss("the cursor went somewhere else, so I pressed nothing") } }
            try same(f)
            show(.acting(f.name), "Pressing \(keys.joined(separator: "+"))", app: f.pid)
            let letter = keys.last?.count == 1 && keys.dropLast().allSatisfy { $0 == "shift" } && (focus?.isField == true || tapped?.pid == f.pid)
            if letter || keys == ["cmd", "v"], focus.map(Safety.looksUp) != true { await writing(f, letter ? keys.last : nil) }
            try Input.key(keys)
            if keys.last == "tab", !keys.contains("cmd") { tabbed = (f.pid, .now) } else if keys.last != "space" { tabbed = nil }
            return did("pressed \(keys.joined(separator: "+"))")
        case .step(.scroll(let lines)):
            let f = try await front(), before = await screen.layout(f), was = Input.pointer
            let window = if let w = await screen.focused(f.pid) { await screen.place(w) ?? .infinite } else { CGRect.infinite }
            var moved = false, area = window.contains(was) ? window : await screen.body(f) ?? window
            for n in 0..<2 where !moved {
                // First what the pointer is over. When nothing moves there, such as over a toolbar, the main part of the window.
                if n == 1 { guard let body = await screen.body(f), !body.contains(Input.pointer) else { break }; area = body }
                try same(f); show(.acting(f.name), "Scrolling", app: f.pid)
                try await Input.scroll(lines, in: area)
                for _ in 0..<5 where !moved { try await sleepMS(90); moved = await screen.layout(f) != before }
            }
            if back, was != Input.pointer { Input.put(was) }
            return did(moved ? "scrolled \(lines)" : "scrolled \(lines), but nothing moved: that is the end")
        case .wheel(let down, let side, let spot):
            let f = try await front(), was = Input.pointer
            var area = await screen.body(f) ?? .infinite
            if let p = spot {
                guard await mine(p, f) else { throw Miss("that spot belongs to another app, not \(f.name)") }
                area = CGRect(x: p.x - 2, y: p.y - 2, width: 4, height: 4)
            } else if area.contains(was) { area = CGRect(x: was.x - 2, y: was.y - 2, width: 4, height: 4) }
            try same(f); show(.acting(f.name), "Scrolling", app: f.pid)
            try await Input.scroll(side == 0 ? down : side, in: area, side: side != 0)
            try await sleepMS(120)
            if back, was != Input.pointer { Input.put(was) }
            return did("scrolled \(side == 0 ? (down > 0 ? "down" : "up") : (side > 0 ? "right" : "left")) \(abs(side == 0 ? down : side))\(spot == nil ? "" : " there")")
        case .step(.glide(let down, _)):
            let f = try await front(), window = await screen.body(f) ?? .infinite, was = Input.pointer
            defer { if back, was != Input.pointer { Input.put(was) } }
            var before = await screen.layout(f), still = 0
            show(.acting(f.name), "Scrolling to the \(down ? "end" : "top")", app: f.pid)
            for _ in 0..<60 {
                try same(f)
                try await Input.scroll(down ? 60 : -60, in: window)
                try await sleepMS(220)
                let now = await screen.layout(f)
                still = now == before ? still + 1 : 0; before = now
                if still >= 3 { return did("scrolled to the \(down ? "end" : "top")") }
            }
            return did("scrolled a long way, and it still goes on")
        case .step(.open(let name)):
            guard let (url, _) = apps.find(name) else { throw Miss("no app called \(Prompt.quote(name, 40)) is installed") }
            let isApp = url.pathExtension == "app", real = isApp ? url.deletingPathExtension().lastPathComponent : "Finder", id = isApp ? Bundle(url: url)?.bundleIdentifier ?? "" : "com.apple.finder"
            try await access(real, id)
            show(.acting(real), "Opening \(url.deletingPathExtension().lastPathComponent)")
            icon = NSWorkspace.shared.icon(forFile: url.path)
            try await apps.open(url)
            return did("opened \(url.deletingPathExtension().lastPathComponent)")
        case .step(.window(let n)):
            guard places.indices.contains(n - 1) else { throw Miss("that window is not on the list, so use windows first") }
            let place = places[n - 1]
            guard let app = NSRunningApplication(processIdentifier: place.pid) else { throw Miss("that window moved or closed") }
            try await access(place.app, app.bundleIdentifier ?? "")
            guard let win = await screen.window(place.pid, at: place.rect, title: place.title, nth: places[..<(n - 1)].filter { $0.pid == place.pid && $0.rect == place.rect }.count) else { throw Miss("that window moved or closed") }
            let goal = Front(pid: place.pid, name: place.app, bundle: app.bundleIdentifier ?? "", window: win)
            show(.acting(place.app), "Bringing it to the front", app: place.pid)
            for n in 0..<60 { if n % 15 == 0 { await screen.raise(goal) }; if Front.current()?.pid == goal.pid { break }; try await sleepMS(20) }
            try same(goal)
            return did("brought the \(Prompt.quote(place.app, 40)) window to the front", place.rect)
        default: throw Miss("I cannot do that here")
        }
    }

    // MARK: Claude

    /// Claude's own app, and its page in a browser, have a narrow way of their own, see `Claude`. Nil for a line that has nothing to do with it or only looks there, and for one that the usual way refuses.
    /// The app needs the owner's wish for it as well. Without that `access` ends every such line here, before anything of the window is read.
    private func claude(_ c: Command.Parsed, _ line: String) async throws -> [String: Any]? {
        switch c.command {
        case .step(.open), .step(.window), .media, .minimize(all: true): return nil     // they name another app, or none
        default: break
        }
        guard let f = Front.current() else { return nil }
        let app = Claude.app(f.bundle)
        if !app { guard Policy.isBrowser(f.bundle), let at = await screen.page(f)?.address, Claude.page(at) else { return nil } }
        try await access(f.name, f.bundle)
        let limits = "in Claude \(Claude.limits)"
        switch c.command {
        case .step(.scroll), .step(.glide), .wheel, .hover, .minimize, .place:
            _ = try await room(f)
            return nil
        case .step(.click(let n)):
            let (shot, i) = try await pick(n, c.named, .look), it = shot.items[i], quote = Prompt.quote(it.target.label, 50)
            if !app, !it.inPage { return nil }     // the browser's own buttons and tabs
            let now = try await room(f), box = await box(now, app)
            guard let k = now.items.firstIndex(where: { CFEqual($0.element, it.element) }), now.targets[k].role == it.target.role, now.targets[k].label == it.target.label else { throw Miss("that control changed, so look again") }
            guard c.hold == nil, await ours(it.element, app) else { throw Miss(limits, rule: "app") }
            let t = now.targets[k]
            if let box, CFEqual(box.element, it.element) {
                guard await screen.enter(it.element, f.pid) else { throw Miss("the message box did not take the cursor") }
                return did("put the cursor into Claude's message box", t.rect)
            }
            if let box, Claude.sends(t, box: box.target) { return try await send(f, now, now.items[k], box, app) }
            let leads = await screen.leads(it.element), listed = await screen.listed(it.element, in: now.window), boxed = await screen.inBox(it.element)
            guard !boxed, Claude.opens(t, address: leads, listed: listed, app: app) else { throw Miss(limits, rule: "app") }
            try same(f); show(.acting(f.name), "Opening \(t.label)", app: f.pid)
            guard await screen.press(it.element) != .no else { throw Miss("\(quote) did not take the press") }
            return did("clicked \(t.role) \(quote)", t.rect)
        case .step(.type(let n, let raw)):
            var meant: Item?
            if let n {
                let (shot, i) = try await pick(n, Command.fieldName(line).map { "click \(n) \($0)" } ?? "click \(n)", .look)
                meant = shot.items[i]
                if !app, !shot.items[i].inPage { return nil }
            } else if !app, await keyed(f)?.isEmpty == true { return nil }     // the address bar has the cursor
            let text = raw.trimmingCharacters(in: .whitespaces)
            if case .deny(let why) = Safety.check(.type(nil, text), target: nil, focus: nil, bundle: "claude") { throw Halt(why) }
            if let why = Claude.refuses(text) { throw Miss("I do not write that to Claude: \(why)") }
            let now = try await room(f)
            guard let box = await box(now, app) else { throw Miss("I cannot tell which is Claude's message box, so I typed nothing") }
            if let meant, !CFEqual(meant.element, box.element) { throw Miss(limits, rule: "app") }
            guard await !screen.inBox(box.element), await screen.enter(box.element, f.pid) else { throw Miss("Claude's message box did not take the cursor, so I typed nothing") }
            // The cursor can open something, and a question can come up at any time. So the window is read once more before the first key.
            let next = try await room(f), still = await self.box(next, app)
            guard next.win == now.win, let still, CFEqual(still.element, box.element) else { throw Miss("something changed in Claude, so I typed nothing. Look again") }
            try await keysGo(to: f)
            show(.acting(f.name), "Typing", app: f.pid)
            await writing(f, text)
            for part in Claude.pieces(text) {
                guard await screen.holds(box.element, f.pid) else { throw Miss("the cursor left Claude's message box, so I stopped typing") }
                try await Input.type(part) { try self.same(f) }
            }
            return did("typed \(text.count) characters into Claude's message box. Nothing is sent yet: for that click “Send”", box.target.rect)
        case .step(.key(let keys)):
            if !app {
                if await keyed(f)?.isEmpty == true || Claude.tabs(keys) { return nil }     // the browser gets them, not the page
                if Safety.leaves(keys) { _ = try await room(f); return nil }
            }
            let why = "in Claude I press no keys, because a key could answer one of its questions"
            switch Keys.same(keys).last ?? "" {
            case "return": throw Miss(why + ". To send, click “Send”")
            case "n" where keys.count == 2: throw Miss(why + ". Click “New chat” or “New session”")
            case "up", "down", "pageup", "pagedown", "home", "end": throw Miss(why + ". Scroll instead")
            default: throw Miss(why, rule: "app")
            }
        case .tap(let x, let y, _, _, _):
            let there = app ? true : await screen.pages(at: CGPoint(x: x, y: y))?.contains { $0.address.map(Claude.page) == true } == true
            if there { throw Miss("in Claude I press only by name, so use click with a number from the list") }
            return nil
        default: return nil
        }
    }

    /// Claude's window, read to its end. While Claude asks its owner something there, nothing is done in it at all.
    private func room(_ f: Front) async throws -> Shot {
        for n in 0..<3 {
            if n > 0 { try await sleepMS(150) }
            let shot = try await look(f, texts: true, budget: 1500, most: 1500, deep: true)
            for it in shot.items where Claude.asks(it.target) {
                // The name of an old chat in the list at the side can sound like a question: "Allow all origins in the server".
                if it.target.label.split(separator: " ").count > 3, await screen.listed(it.element, in: shot.window) { continue }
                throw Miss("Claude is asking the owner something, so I do nothing there", rule: "app")
            }
            try same(f)
            if shot.complete { return shot }
        }
        throw Miss("I could not read Claude's window to its end, so I do nothing there")
    }
    /// Whether a thing belongs to Claude's own page, and not to something that is only shown in it: an artifact, a preview, a site.
    private func ours(_ node: AXUIElement, _ app: Bool) async -> Bool {
        await screen.pages(node).first?.address.map { Claude.own($0, app: app) } ?? false
    }
    /// The box for the next message.
    private func box(_ shot: Shot, _ app: Bool) async -> Item? {
        var fields: [Item] = []
        for it in shot.items where ["textarea", "field"].contains(it.target.role) { if await ours(it.element, app) { fields.append(it) } }
        return Claude.box(fields.map(\.target)).map { fields[$0] }
    }
    /// Sends what stands in the message box. The owner sees the words and says yes every time, also when the other questions are off.
    private func send(_ f: Front, _ was: Shot, _ button: Item, _ field: Item, _ app: Bool) async throws -> [String: Any] {
        guard await !screen.inBox(button.element), await !screen.inBox(field.element) else { throw Miss("in Claude \(Claude.limits)", rule: "app") }
        guard let text = await screen.written(field.element)?.trimmed, !text.isEmpty else { throw Miss("I cannot read what stands in Claude's message box, so I do not send it") }
        let (quote, whole) = Safety.quoted(text), m = await moment(f)
        guard try await ask("Send this to Claude?", "“\(quote)”", hand: !whole, f, m, strict: Claude.agrees(text)) else { throw Halt("the owner said no to sending that to Claude") }
        // The answer took a while. The yes was for these words, in this chat, by this button.
        let now = try await room(f), box = await box(now, app)
        guard now.win == was.win, let box, CFEqual(box.element, field.element), await screen.written(box.element)?.trimmed == text,
              let b = now.items.first(where: { CFEqual($0.element, button.element) })?.target, b.label == button.target.label, Claude.sends(b, box: box.target),
              await ours(button.element, app), await !screen.inBox(button.element) else { throw Miss("something changed in Claude since I asked, so I sent nothing. Look again") }
        try same(f); show(.acting(f.name), "Sending", app: f.pid)
        guard await screen.press(button.element) != .no else { throw Miss("“Send” did not take the press") }
        // Only an empty box says that the words are on their way. A second press could send them twice.
        for _ in 0..<20 {
            try await sleepMS(100)
            if await screen.written(field.element)?.trimmed != text { wrote = nil; return did("sent it to Claude", b.rect) }
        }
        return did("pressed “Send”, but the words still stand in Claude's message box, so look", b.rect)
    }

    /// Checks a spot from the last picture: it must still look the same, belong to the app in front, and every name it goes by passes the same rules as a control.
    /// `free`: no question here, because a card is only moved, whatever is written on it, or because the owner was asked already. True when the owner was asked and said yes.
    @discardableResult private func spot(_ p: CGPoint, _ what: String, _ f: Front, right: Bool, free: Bool = false) async throws -> Bool {
        guard Eyes.open, let seen = eyes.last, seen.area.contains(p) else { throw Miss("take a picture of that place first") }
        guard ProcessInfo.processInfo.systemUptime - seen.at < 90 else { throw Miss("the last picture is too old, so look again") }
        let calm = try await eyes.same(p, as: seen), other = Miss("that spot looks different now, so look again\(Safety.moves(f.bundle) ? ". If a film plays there, stop it first" : "")")
        // Where a film plays it is enough that only the light changed there, or only the spot itself and nothing around it.
        if !calm { guard Safety.moves(f.bundle), try await eyes.close(p, as: seen) else { throw other } }
        guard await mine(p, f) else { throw Miss("that spot belongs to another app, not \(f.name)") }
        // That is never enough for what sends, deletes, pays or would ask, also when the owner switched the questions off.
        if !calm, await weighs(called(p, what, f), f) { throw other }
        guard !right, !free else { return false }
        // One click, one question, whatever number of names it goes by.
        for t in await called(p, what, f) {
            let said = Safety.agrees(t.label) || (Safety.answers(f.bundle) && Safety.permits(t)) ? await screen.around(at: p, t.label) : Safety.risky(t.label) ? await screen.boxed(at: p) : ""
            if try await gate(.click(1), t, nil, f, said: said) { return true }
        }
        return false
    }
    /// Whether a press on something that goes by these names could do more than a person would do without thinking.
    private func weighs(_ names: [Target], _ f: Front) async -> Bool {
        let place = await readers(f), drafting = await waiting(f)
        return names.contains { Safety.risky($0.label) || Safety.agrees($0.label) || Safety.check(.click(1), target: $0, focus: nil, bundle: f.bundle, drafting: drafting, place: place) != .allow }
    }
    /// All names of a spot, see `Safety.names`. `what` is Claude's.
    private func called(_ p: CGPoint, _ what: String, _ f: Front) async -> [Target] {
        let own = await screen.at(p).map { Target(role: $0.role, label: $0.label, rect: $0.rect) }, written = await eyes.text(at: p) ?? ""
        return Safety.names(what, own: own, seen: written, browser: Policy.isBrowser(f.bundle), around: await screen.names(at: p))
    }
    /// Inside one window a drag is quick. Everything else, and the same drag once more, takes its time.
    private func way(_ what: String, _ a: CGPoint, _ b: CGPoint, _ hold: Command.Hold?, _ f: Front) async -> Carry {
        let again = dragged.again(what, a, now: ProcessInfo.processInfo.systemUptime), one = await screen.together(a, b)
        return .fitting(from: a, to: b, bundle: f.bundle, one: one, held: hold != nil, again: again)
    }
    /// Asks before something is dropped where it is lost, sent or installed. True when the owner was asked and said yes.
    @discardableResult private func drop(_ from: [String], _ to: String, _ f: Front) async throws -> Bool {
        let place = await readers(f), names = from.filter { !$0.trimmed.isEmpty }, what = names.first { Safety.dropAsks($0, "", place: place, bundle: f.bundle) } ?? names.first ?? "this"
        // In the AirDrop window of Finder every place is somebody else's Mac or phone.
        var to = to
        if f.bundle == "com.apple.finder", Router.key(await screen.title(f)) == "airdrop" { to = "AirDrop " + to }
        guard Policy.alwaysAsks(f.bundle) || (asks && Safety.dropAsks(what, to, place: place, bundle: f.bundle)) else { return false }
        guard try await ask("Drag “\(Safety.plain(what))”\(to.isEmpty ? "" : " to “\(Safety.plain(to))”") in \(f.name)?", hand: Safety.handOnly(from: what, to: to, bundle: f.bundle, place: place), f, await moment(f)) else { throw Halt("the owner said no to the drag") }
        return true
    }
    /// Asks before Finder opens a file that runs or installs something. The name on the screen can hide which kind it is.
    @discardableResult private func starts(_ f: Front, when opens: Bool, _ file: String? = nil) async throws -> Bool {
        guard opens, f.bundle == "com.apple.finder", asks else { return false }
        let files = if let file { [file] } else { await screen.picked(f.pid) + [aimed].compactMap { $0 } }
        guard let name = files.first(where: Safety.launches) else { return false }
        guard try await ask("Open “\(Safety.plain(name))”? It can run or install something.", hand: true, f, await moment(f)) else { throw Halt("the owner said no to that") }
        return true
    }

    /// The part of the screen windows may use, counted from the top left.
    private static func area(for r: CGRect) -> CGRect {
        let high = NSScreen.screens.first?.frame.height ?? 0
        let all = NSScreen.screens.map { s in CGRect(x: s.visibleFrame.minX, y: high - s.visibleFrame.maxY, width: s.visibleFrame.width, height: s.visibleFrame.height) }
        return all.max { a, b in let x = a.intersection(r), y = b.intersection(r); return (x.isNull ? 0 : x.width * x.height) < (y.isNull ? 0 : y.width * y.height) } ?? r
    }

    private func press(_ shot: Shot, _ i: Int, count: Int = 1, right: Bool = false, hold: Command.Hold? = nil, back: Bool) async throws -> [String: Any] {
        let it = shot.items[i], plain = count == 1 && !right, f = try await front(plain ? .press : .full)
        guard f.pid == shot.pid else { throw Miss("another app is in front now") }
        try await usable(screen.pages(it.element), f)
        if !right {
            var asked = false
            if count == 2 { asked = try await starts(f, when: true, screen.file(it.element) ?? it.target.label) }
            let said = Safety.agrees(it.target.label) || (Safety.answers(f.bundle) && Safety.permits(it.target)) ? await screen.around(it.element, it.target.label) : Safety.risky(it.target.label) ? await screen.boxed(it.element) : ""
            // "Reply" and "Comment" open a box on one page and publish it on the next. With words in a box they count as sending.
            if !asked, Safety.posts(it.target) {
                let m = await moment(f), detail = Safety.sendDetail((m?.fields ?? []).filter { Safety.box($0.0) })
                if detail != nil ? true : await wroteLately(f) {
                    asked = true
                    if asks || Policy.alwaysAsks(f.bundle) {
                        guard try await ask(plainly(it.target.label, f, m), detail, hand: Safety.handOnly(.click(1), it.target.label, bundle: f.bundle), f, m) else { throw Halt("the owner said no to that") }
                        wrote = nil
                    }
                }
            }
            if !asked { asked = try await gate(.click(i + 1), it.target, nil, f, tells: Safety.sends(it.target), said: said) }
            // The click goes to the middle of it as it is now, and there something else can be: a "Delete" in the middle of a row.
            var other = asked ? [] : await screen.names(it.element)
            if !asked, let r = await screen.again(it, files: shot.files)?.rect { other += await screen.names(at: CGPoint(x: r.midX, y: r.midY)) }
            for t in other where !asked && t.label != it.target.label { asked = try await gate(.click(i + 1), t, nil, f, tells: Safety.sends(t), said: said.isEmpty && Safety.risky(t.label) ? await screen.boxed(it.element) : said) }
            aimed = nil
        } else if f.bundle == "com.apple.finder" { aimed = await screen.file(it.element) ?? it.target.label }
        // The question may have taken a while: the same control must still be there, under the same name.
        guard let now = await screen.again(it, files: shot.files), now.role == it.target.role, now.label == it.target.label else { throw Miss("that control changed, so look again") }
        try await usable(screen.pages(it.element), f)
        let point = CGPoint(x: now.rect.midX, y: now.rect.midY), was = Input.pointer
        try same(f); show(.acting(f.name), "\(right ? "Right-clicking" : count == 2 ? "Opening" : "Clicking") \(now.label)", app: f.pid)
        if plain, Safety.opensText(now.label) { tapped = (f.pid, .now) }
        // Web pages move while they load, so there the thing itself is pressed, not its place. A real click is the second way.
        // The idea is from Freefall (MIT, see NOTICES.md).
        if plain, hold == nil, Policy.isBrowser(f.bundle) {
            if now.isField, await screen.enter(it.element, f.pid) { return did("put the cursor into \(now.role) \(Prompt.quote(now.label, 50))", now.rect) }
            try same(f)
            if await screen.press(it.element) != .no { return did("clicked \(now.role) \(Prompt.quote(now.label, 50))", now.rect) }
        }
        switch await screen.hit(it.element, at: point, pid: f.pid) {
        case .clear:
            try same(f); try Input.click(point, count: count, right: right, hold: hold)
            // The owner's own pointer goes back to where it was.
            if back { try await sleepMS(45); if !Task.isCancelled { Input.put(was) } }
        case .covered:
            try same(f)
            guard plain, hold == nil, await screen.press(it.element) != .no else { throw Miss("something covers that control") }
        case .otherApp: throw Miss("another app covers that control")
        }
        return did("\(right ? "right-clicked" : count == 2 ? "double-clicked" : "clicked") \(now.role) \(Prompt.quote(now.label, 50))", now.rect)
    }

    /// The pages that would get the keys. Other apps than browsers only have one around the cursor, if any.
    private func keyed(_ f: Front) async -> [Screen.Page]? { await screen.keyed(f, browser: Policy.isBrowser(f.bundle)) }

    /// An app can look like the front one a moment before it gets the keys.
    private func keysGo(to f: Front) async throws {
        for n in 0..<100 {
            let now = await screen.typing(), app = now == f.pid ? nil : now.flatMap { NSRunningApplication(processIdentifier: $0) }
            if KeyOwner.ready(owner: now, wanted: f.pid, ownerIsApp: app?.activationPolicy == .regular, alone: true) { return }
            if n % 25 == 15 { await screen.raise(f) }
            try await sleepMS(20)
        }
        throw Miss("\(f.name) did not take the keyboard, so I pressed nothing")
    }

    /// True when the owner was asked and said yes.
    /// `tells`: the question also says who gets it and what it says. `said`: what the box around the button says.
    @discardableResult private func gate(_ step: Step, _ target: Target?, _ focus: Target?, _ f: Front, tells: Bool = false, said: String = "") async throws -> Bool {
        if case .click = step, target?.role == "menuitem", Router.key(target?.label.components(separatedBy: " > ").last ?? "").hasPrefix("open"), try await starts(f, when: true) { return true }
        if Safety.answers(f.bundle), let asked = try await assistant(step, target, focus, f) { return asked }
        // Most things pass. What only asks because words could reach somebody is let through where nobody reads them, or where none are waiting.
        var first = Safety.check(step, target: target, focus: focus, bundle: f.bundle, said: said), place = Safety.Readers.other
        if first != .allow {
            place = await readers(f)
            first = Safety.check(step, target: target, focus: focus, bundle: f.bundle, place: place, said: said)
            if first != .allow, Safety.check(step, target: target, focus: focus, bundle: f.bundle, drafting: false, place: place, said: said) == .allow, await !waiting(f) { first = .allow }
        }
        var verdict = first
        // The browser's own pages for settings and extensions are its System Settings.
        let browser = Policy.isBrowser(f.bundle), settings = browser ? await screen.page(f)?.address.map(Policy.isSettings) == true : false
        // Leave for an AI to work this Mac is the owner's to give, also when they switched the questions off.
        let leave = if case .click = step, Safety.answers(f.bundle), let target { Safety.permits(target, said: said) } else { false }, must = Policy.alwaysAsks(f.bundle) || settings || leave
        var label = target?.label ?? ""
        // "Delete" in a note is taken back with command Z. In the box that asks whether to save it is the end of the work.
        if place == .notes || Safety.writes(f.bundle), Router.key(label) == "delete", await screen.asksToSave(f.pid) { label = "Don’t Save"; verdict = .confirm("Close without saving?") }
        if must, verdict == .allow {
            switch step {
            // Return and space press what has the cursor. In a search field they only look something up.
            case .key(let keys): if ["return", "space"].contains(Keys.same(keys).last ?? ""), focus?.isField != true { verdict = .confirm("Press \(keys.joined(separator: "+"))\(focus.map { $0.label.isEmpty ? "" : " on “\(Safety.plain($0.label))”" } ?? "") in \(f.name)?") }
            case .type: break
            default: verdict = .confirm("Click “\(Safety.plain(target?.label ?? focus?.label ?? "this"))” in \(f.name)?")
            }
        }
        switch verdict {
        case .allow: return false
        case .deny(let why): throw Halt(why)
        case .confirm(var words):
            guard asks || must else { return false }
            // One look for the whole question: who gets it, what it says, and what must still be in front after the yes.
            let m = await moment(f), site = browser ? m?.address.flatMap(Policy.site) : nil
            if !must, case .click = step, !label.isEmpty { words = plainly(label, f, m) }
            if case .key(let keys) = step, Keys.same(keys) == ["return"], Safety.chats(f.bundle) || site?.chat == true { words = plainly("Send", f, m) }
            let detail = tells ? Safety.sendDetail(m?.fields ?? []) : said.isEmpty ? nil : "“\(Safety.plain(said, 90))”"
            guard try await ask(words, detail, hand: settings || Safety.handOnly(step, target == nil && focus?.isField == true ? "" : label.isEmpty ? focus?.label ?? "" : label, bundle: f.bundle, place: place, said: said), f, m) else { throw Halt("the owner said no to: \(words)") }
            wrote = nil     // they said yes, so what was written is on its way
            return true
        }
    }

    /// ChatGPT can work this Mac by itself. So words with something risky in them are shown before they go to it, and while it asks for leave no key is pressed that could be the answer.
    /// True when the owner was asked and said yes, nil when the usual rules go on.
    private func assistant(_ step: Step, _ target: Target?, _ focus: Target?, _ f: Front) async throws -> Bool? {
        // In a browser of the same family only the page of the AI itself is meant.
        if Policy.isBrowser(f.bundle), await readers(f) != .ai { return nil }
        let field = focus?.isField == true
        var goes = false, blind = false, now = "", key = ""
        switch step {
        case .click: goes = target.map(Safety.dispatches) == true; blind = goes || target.map { Router.key($0.label).isEmpty || Safety.steps($0) } ?? true
        case .type(_, let text): goes = text.contains(where: \.isNewline); blind = !field; now = text
        case .key(let keys):
            if Safety.harmless(keys, bundle: f.bundle) || Safety.leaves(keys) { return nil }
            let last = Keys.same(keys).last ?? "", with = Set(keys.dropLast())
            goes = last == "return" && with.isDisjoint(with: ["shift", "option"]); key = keys.joined(separator: "+")
            blind = !(field && last.count == 1 && with.isSubset(of: ["shift", "option"]))     // a letter goes into the field
        default: return nil
        }
        // A field for commands in there is a terminal like any other.
        if let focus, Safety.commands(focus), target == nil {
            switch Safety.check(step, target: nil, focus: focus, bundle: "terminal") {
            case .allow: return false
            case .deny(let why): throw Halt(why)
            case .confirm(let words): guard try await ask(words, hand: true, f, await moment(f)) else { throw Halt("the owner said no to: \(words)") }; return true
            }
        }
        if focus.map(Safety.looksUp) == true, target == nil { goes = false }     // it only looks something up
        guard goes || blind else { return nil }
        let m = await moment(f), nameless = target.map { Router.key($0.label).isEmpty } ?? false
        var words = "", hidden = false
        if goes {
            func flat(_ s: String) -> String { s.split(whereSeparator: \.isWhitespace).joined(separator: " ") }
            let read = (m?.fields ?? []).filter { Safety.box($0.0) && !Safety.looksUp($0.0) }.map(\.1).filter { !$0.trimmed.isEmpty }, typed = await wroteLately(f) ? wrote?.texts ?? [] : []
            // Some boxes do not say what is in them, so what was typed there counts as well.
            let more = typed.compactMap { $0 }.filter { t in !read.contains { flat($0).contains(flat(t)) } }
            words = (read + (more.isEmpty ? [] : [more.joined()]) + [now]).filter { !$0.trimmed.isEmpty }.joined(separator: "\n")
            hidden = read.isEmpty && (typed.contains(nil) || (words.isEmpty && m?.whole != true && !nameless))
        }
        let heavy = Safety.heavy(words), (quote, whole) = Safety.quoted(words)
        if blind, asking(m, focus) {
            if case .type = step { throw Miss("I cannot tell where the words would go, and \(f.name) may be asking for leave to do something") }
            guard try await ask("\(f.name) may be asking for leave to do something. \(key.isEmpty ? "Click “\(Safety.plain(target?.label ?? ""))” there" : "Press \(key) there")?", heavy ? "“\(quote)”" : nil, hand: true, f, m) else { throw Halt("the owner said no to that") }
            return true
        }
        guard goes else { return nil }
        if asks, heavy || hidden {
            guard try await ask("Send this to \(f.name)?", hidden ? "I cannot read what stands in the box." : "“\(quote)”", hand: !whole || Safety.orders(words), f, m) else { throw Halt("the owner said no to sending that") }
            wrote = nil
            return true
        }
        wrote = nil     // it goes now, so it does not wait any more
        return nil
    }
    /// Whether such an app shows a question about leave. When the window cannot be read, only a cursor in a text field says no.
    private func asking(_ m: Moment?, _ focus: Target?) -> Bool {
        if let focus, Safety.permission(focus) || Safety.permits(focus, said: "?") { return true }
        guard let m else { return focus?.isField != true }
        return m.leave || (!m.whole && focus?.isField != true)
    }

    /// Who would read what is written in this window.
    private func readers(_ f: Front) async -> Safety.Readers {
        if Safety.writes(f.bundle) { return .notes }
        if Safety.answers(f.bundle), !Policy.isBrowser(f.bundle) { return .ai }
        guard Policy.isBrowser(f.bundle), let address = await screen.page(f)?.address else { return .other }
        return Policy.place(address)
    }
    /// Words that were typed here lately, or that stand in a box of the window, could still be sent. Some boxes do not say what is in them, so what was typed is remembered.
    private func waiting(_ f: Front) async -> Bool { if await wroteLately(f) { true } else { await screen.drafting(f.pid) } }
    /// What was written on one site does not wait on another. When nobody can tell which site it is, it does.
    private func wroteLately(_ f: Front) async -> Bool {
        guard let w = wrote, w.pid == f.pid, w.at.duration(to: .now) < .seconds(300) else { return false }
        guard let was = w.site, let now = await host(f) else { return true }
        return was == now
    }
    /// `text` is nil for what was pasted: nobody here knows what it says.
    private func writing(_ f: Front, _ text: String? = nil) async {
        let before = await wroteLately(f) ? wrote?.texts ?? [] : []
        wrote = (f.pid, await host(f), .now, (before + [text]).suffix(20))
    }
    private func host(_ f: Front) async -> String? { Policy.isBrowser(f.bundle) ? await screen.page(f)?.address.flatMap { URLComponents(string: $0)?.host } : nil }
    private var wrote: (pid: pid_t, site: String?, at: ContinuousClock.Instant, texts: [String?])?

    // MARK: the owner

    /// "Send it to Rohan 101?" says more than "Click “Send”?".
    private func plainly(_ label: String, _ f: Front, _ m: Moment?) -> String {
        var place = "in \(f.name)"
        if Policy.isBrowser(f.bundle), let site = m?.address.flatMap(Policy.site) { place = "\(site.chat ? "in" : "on") \(site.name)" }
        return Safety.plainly(label, place: place, who: m?.partner)
    }
    /// What is in front, read to its end if that can be done in two seconds.
    private func moment(_ f: Front) async -> Moment? {
        let browser = Policy.isBrowser(f.bundle), leave = Safety.answers(f.bundle), m = await screen.moment(f, browser: browser, leave: leave)
        return m?.whole == false ? await screen.moment(f, browser: browser, budget: 1500, leave: leave) ?? m : m
    }
    /// What was in front when the question came must still be there after the yes. A page may need a moment to settle, so it gets three looks.
    private func still(_ f: Front, _ was: Moment?) async throws {
        for n in 0..<3 {
            if n > 0 { try await sleepMS(120) }
            try same(f)
            let now = await moment(f)
            if let was, let now { if was.same(now) { return } } else if was == nil, now == nil { return }
        }
        throw Miss("something else is in front now than when I asked, so I did nothing. Look again")
    }

    /// Waits until no other question is open. One is never put in the place of another: the owner may be about to answer it.
    private func free() async throws {
        for _ in 0..<1300 where question != nil { try await sleepMS(50) }
        guard question == nil else { throw Miss("another question is still open") }
    }
    /// Shows a question and waits for the owner: a real click, or a spoken yes or no when `hand` is false. No answer in 60 seconds is a no.
    /// With `f` and `m` a yes only counts for what was in front when the question came.
    /// `strict`: a bare "yes" is not enough, it has to say to what.
    private func ask(_ title: String, _ detail: String? = nil, hand: Bool, _ f: Front? = nil, _ m: Moment? = nil, strict: Bool = false) async throws -> Bool {
        try await free()
        let words = title + (detail.map { " " + $0 } ?? ""), before = (old: talk.old, strict: talk.strict || strict), full = SpokenAnswer.full(title)
        asked += 1; answer = nil; by = "nobody"; came = .now
        way = hand ? .click : .voice(before.strict ? full : nil); question = words
        let ear = hand ? nil : await Ear.open(f?.bundle ?? ""), id = asked
        defer { ear?.stop(); question = nil; grace = .now + .milliseconds(900); tell(["ev": "answered", "yes": answer ?? false, "by": by]) }
        if let ear {
            var first = SpokenAnswer(asked: CACurrentMediaTime(), question: title, old: before.old, strict: before.strict, live: ear.live, after: spoke); ear.tell(&first)
            showWay(first, full, id)
            ear.hear(first, turned: { a in Task { @MainActor in self.showWay(a, full, id) } },
                     done: { yes in Task { @MainActor in if self.open(id) { self.by = "voice"; self.spoke = CACurrentMediaTime(); self.answer = yes } } },
                     lost: { Task { @MainActor in self.showWay(.click, id) } })
        } else { showWay(.click, id) }
        for _ in 0..<1200 {
            if let answer { if answer, let f { try await still(f, m) }; return answer }
            try await sleepMS(50)
        }
        return false
    }
    /// That very question is still waiting.
    private func open(_ id: Int) -> Bool { asked == id && question != nil && answer == nil }
    private func showWay(_ a: SpokenAnswer, _ full: String, _ id: Int) { showWay(!a.counts ? .click : .voice(a.strict ? full : nil), id) }
    private func showWay(_ now: Way, _ id: Int) {
        guard open(id), let question else { return }
        way = now
        var e: [String: Any] = ["ev": "question", "words": question]
        if case .voice(let say) = now { e["voice"] = true; e["say"] = say ?? "" }
        tell(e)
    }

    /// Only the owner's own mouse can answer. A click made by a program, this one or Jarvis's included, carries that program's number.
    static func byHand(_ event: NSEvent?) -> Bool {
        guard let event, [.leftMouseUp, .leftMouseDown].contains(event.type), let raw = event.cgEvent else { return false }
        return raw.getIntegerValueField(.eventSourceUnixProcessID) == 0 && ProcessInfo.processInfo.systemUptime - event.timestamp < 1
    }
    /// A click right after a question came was on its way before, to the question that stood there until then.
    func reply(_ yes: Bool, by event: NSEvent?) { if question != nil, answer == nil, came.duration(to: .now) > .milliseconds(400), Self.byHand(event) { by = "click"; answer = yes } }

    /// Any click or key by the owner, or a real push of the mouse, stops a step that is running. Jarvis's line hears of it too.
    func noticed(_ e: NSEvent) {
        guard working || game != nil || !ears.isEmpty, !Input.isOurs(e), e.cgEvent?.getIntegerValueField(.eventSourceUnixProcessID) == 0 else { return }
        let stops = question == nil && grace < .now
        switch e.type {
        case .mouseMoved, .leftMouseDragged:
            guard hand.moved(e.deltaX, e.deltaY, at: e.timestamp) else { return }
            if stops { halt("the owner moved the mouse") }
            if e.timestamp - pushed > 0.4 { pushed = e.timestamp; tell(["ev": "push"]) }
        case .keyDown:
            let esc = e.keyCode == 53
            if esc { game?.finish("the owner pressed Escape") }
            if stops || esc { halt(esc ? "the owner pressed Escape" : "the owner pressed a key") }
            tell(["ev": esc ? "esc" : "key"])
        default:
            if stops { halt("the owner clicked") }
            let p = Input.pointer
            tell(["ev": "click", "at": [Int(p.x), Int(p.y)]])
        }
    }
}
