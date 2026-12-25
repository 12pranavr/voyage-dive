import AppKit
import ApplicationServices
import HandsCore

struct Item: @unchecked Sendable {
    let target: Target
    let element: AXUIElement
    /// The place in the same list of the row it sits in.
    var row: Int?
    /// It is part of a web page, not of the app around it.
    var inPage = false
}

struct Shot: @unchecked Sendable {
    let pid: pid_t
    let app, bundle: String
    let window: CGRect
    let items: [Item]
    let complete: Bool
    let ms: Double
    /// The window it was read from.
    var win: Win?
    /// The web page in it, the outermost one.
    var page: Screen.Page?
    var targets: [Target] { items.map(\.target) }
    var rows: [Int?] { items.map(\.row) }
    /// In Finder the names of files stand in text fields.
    var files: Bool { bundle == "com.apple.finder" }
    /// False when only the menu bar and the window's own buttons answered.
    var hasPage: Bool { items.contains { $0.target.role != "menu" && $0.target.role != "window button" } }
}

/// What was in front when a question came up. All of it from one look, so that the question and what must still be there after the yes are about the same thing.
struct Moment: Sendable {
    let win: Win, scene: Scene, fields: [(Target, String)], partner: String?, address: String?
    /// The window was read to its end.
    let whole: Bool
    /// Something in it asks for leave: "Allow", "Deny". Only looked for in an app such as ChatGPT.
    var leave = false
    func same(_ o: Moment) -> Bool { win == o.win && scene == o.scene }
}

/// One window of an app, so two requests can work in two windows of the same browser.
struct Win: Equatable, @unchecked Sendable {
    let element: AXUIElement
    static func == (a: Win, b: Win) -> Bool { CFEqual(a.element, b.element) }
}

struct Front: Sendable {
    let pid: pid_t
    let name, bundle: String
    var window: Win?
    /// Without a known window, the whole app counts.
    func same(_ o: Front) -> Bool { pid == o.pid && (window == nil || o.window == nil || window! == o.window!) }
    @MainActor static func current() -> Front? {
        guard let a = NSWorkspace.shared.frontmostApplication, a.processIdentifier != getpid() else { return nil }
        return Front(pid: a.processIdentifier, name: a.localizedName ?? "App", bundle: a.bundleIdentifier ?? "")
    }
}

extension Front {
    /// The app whose window is nearest the top, apart from Dive. Window owners only, no titles.
    @MainActor static func behind() -> NSRunningApplication? {
        let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
        return list.lazy.filter { $0[kCGWindowLayer as String] as? Int == 0 }
            .compactMap { ($0[kCGWindowOwnerPID as String] as? pid_t).flatMap(NSRunningApplication.init(processIdentifier:)) }
            .first { $0.processIdentifier != getpid() && $0.activationPolicy == .regular }
    }
}

/// Reads the front window through Accessibility. All calls leave the main thread.
actor Screen {
    private static let keys = [kAXRoleAttribute, kAXSubroleAttribute, kAXTitleAttribute, kAXDescriptionAttribute, kAXEnabledAttribute,
                               kAXPositionAttribute, kAXSizeAttribute, kAXChildrenAttribute, kAXPlaceholderValueAttribute, kAXHelpAttribute]
    private static let kinds: [String: String] = [
        kAXButtonRole: "button", kAXCheckBoxRole: "checkbox", kAXRadioButtonRole: "radio", "AXLink": "link",
        kAXPopUpButtonRole: "popup", kAXMenuButtonRole: "menu", kAXMenuItemRole: "menuitem", kAXMenuBarItemRole: "menu",
        kAXTextFieldRole: "field", kAXTextAreaRole: "textarea", kAXComboBoxRole: "field", kAXRowRole: "row",
        kAXDisclosureTriangleRole: "disclosure",
    ]
    private let system = AXUIElementCreateSystemWide()

    init() { AXUIElementSetMessagingTimeout(system, 0.25) }

    static func isBrowser(_ bundle: String) -> Bool {
        bundle.range(of: #"^(com\.brave\.Browser|com\.google\.Chrome|org\.chromium|com\.microsoft\.edgemac|com\.vivaldi|com\.operasoftware|company\.thebrowser|ai\.perplexity\.comet)"#, options: .regularExpression) != nil
    }

    /// Browsers and Electron apps build their control list only when asked, each with its own switch.
    func prepare(_ pid: pid_t, _ bundle: String, force: Bool = false) {
        if force || Self.isBrowser(bundle) || bundle == "com.spotify.client" {
            AXUIElementSetAttributeValue(AXUIElementCreateApplication(pid), "AXEnhancedUserInterface" as CFString, kCFBooleanTrue)
            return
        }
        AXUIElementSetAttributeValue(AXUIElementCreateApplication(pid), "AXManualAccessibility" as CFString, kCFBooleanTrue)
    }

    /// The window the owner would type into.
    func focused(_ pid: pid_t) -> Win? { element(AXUIElementCreateApplication(pid), kAXFocusedWindowAttribute).map(Win.init) }

    /// The ordinary windows of an app, without the helper windows macOS lists beside them.
    func windows(_ pid: pid_t) -> [Win] {
        (copy(AXUIElementCreateApplication(pid), kAXWindowsAttribute) as? [AXUIElement] ?? [])
            .filter { copy($0, kAXSubroleAttribute) as? String == kAXStandardWindowSubrole }.map(Win.init)
    }

    func exists(_ front: Front) -> Bool { front.window.map { copy($0.element, kAXRoleAttribute) != nil } ?? false }

    /// Brings one window to the front, also over another window of the same app.
    func raise(_ front: Front) {
        if let w = front.window?.element {
            AXUIElementSetAttributeValue(w, kAXMainAttribute as CFString, kCFBooleanTrue)
            AXUIElementPerformAction(w, kAXRaiseAction as CFString)
        }
        AXUIElementSetAttributeValue(AXUIElementCreateApplication(front.pid), kAXFrontmostAttribute as CFString, kCFBooleanTrue)
    }

    /// The window this request works in, or the app's own choice when that window is gone.
    private func window(_ front: Front) -> AXUIElement? {
        if let w = front.window?.element, copy(w, kAXRoleAttribute) != nil { return w }
        let app = AXUIElementCreateApplication(front.pid)
        // The desktop and the Dock have no window. Their things hang directly under the app.
        return Self.main(of: app, self) ?? children(app).first { ["AXScrollArea", "AXList"].contains(copy($0, kAXRoleAttribute) as? String ?? "") }
    }

    /// Notification Center has windows but never a main one.
    /// The window of an app at a place the window list gave. Of windows that lie exactly on top of each other, the one with this title, or else the one that is as far down in the pile.
    func window(_ pid: pid_t, at place: CGRect, title: String = "", nth: Int = 0) -> Win? {
        let found = (copy(AXUIElementCreateApplication(pid), kAXWindowsAttribute) as? [AXUIElement] ?? []).filter { w in
            guard let r = rect(read(w, [kAXPositionAttribute, kAXSizeAttribute]), 0) else { return false }
            return abs(r.minX - place.minX) < 4 && abs(r.minY - place.minY) < 4 && abs(r.width - place.width) < 4 && abs(r.height - place.height) < 4
        }
        if found.count < 2 { return found.first.map(Win.init) }
        let named = title.isEmpty ? [] : found.filter { (copy($0, kAXTitleAttribute) as? String ?? "").hasPrefix(title) }
        if named.count == 1 { return Win(element: named[0]) }
        return found.indices.contains(nth) ? Win(element: found[nth]) : nil
    }

    func place(_ w: Win) -> CGRect? { rect(read(w.element, [kAXPositionAttribute, kAXSizeAttribute]), 0) }

    struct Page: Sendable { let address: String?, title: String }
    /// The web pages a thing sits in, from the inside out: a frame, then the page around it. Empty for what belongs to the app itself, such as a tab or the address bar.
    /// A page without an address means that nobody can tell which page it is.
    private func address(_ v: AnyObject?) -> String? { (v as? URL)?.absoluteString ?? v as? String }
    func pages(_ node: AXUIElement) -> [Page] {
        var out: [Page] = [], at = node
        for _ in 0..<400 {
            let v = read(at, [kAXRoleAttribute, kAXParentAttribute, "AXURL", kAXTitleAttribute, kAXDescriptionAttribute])
            guard let role = v[0] as? String else { break }
            if role == "AXWebArea" { out.append(Page(address: address(v[2]), title: [v[3] as? String, v[4] as? String].compactMap { $0 }.joined(separator: " "))) }
            if role == kAXWindowRole || role == kAXApplicationRole { return out }
            guard let up = v[1], CFGetTypeID(up) == AXUIElementGetTypeID() else { break }
            at = up as! AXUIElement
        }
        return out + [Page(address: nil, title: "")]
    }
    func pages(at point: CGPoint) -> [Page]? {
        var found: AXUIElement?
        guard AXUIElementCopyElementAtPosition(system, Float(point.x), Float(point.y), &found) == .success, let found else { return nil }
        return pages(found)
    }
    /// The pages that would get the keys: around the thing with the cursor, or the page of the window when a browser only names its window.
    /// Empty when a field of the app itself has it, such as the address bar. Nil when nobody can tell.
    func keyed(_ front: Front, browser: Bool) -> [Page]? {
        let node = cursor(front.pid), around = node.map(pages) ?? []
        if !browser || !around.isEmpty { return around }
        if let node, [kAXTextFieldRole, kAXTextAreaRole, kAXComboBoxRole].contains(copy(node, kAXRoleAttribute) as? String ?? "") { return [] }
        return page(front).map { [$0] }
    }
    func cursor(_ pid: pid_t) -> AXUIElement? { element(AXUIElementCreateApplication(pid), kAXFocusedUIElementAttribute) }

    /// The main web page of a window. Nil when there is none, or none that can be read.
    func page(_ front: Front) -> Page? {
        if let node = cursor(front.pid), let p = pages(node).last(where: { $0.address != nil }) { return p }
        guard let window = window(front) else { return nil }
        let small: Set<String> = [kAXButtonRole, kAXRadioButtonRole, kAXStaticTextRole, kAXImageRole, kAXMenuButtonRole, kAXPopUpButtonRole, kAXTextFieldRole, kAXToolbarRole], deadline = ContinuousClock.now + .milliseconds(200)
        var queue = [window], i = 0
        while i < queue.count, i < 3000, .now < deadline {
            let v = read(queue[i], [kAXRoleAttribute, kAXChildrenAttribute]); i += 1
            guard let role = v[0] as? String, !small.contains(role) else { continue }
            if role == "AXWebArea", let p = pages(queue[i - 1]).last { return p }
            queue += (v[1] as? [AXUIElement] ?? []).prefix(200)
        }
        return nil
    }

    /// The page that fills this spot, looked for from the window down, for a place where macOS names nothing. Nil when there is none, or when more than one lies there.
    func page(_ front: Front, around point: CGPoint) -> Page? {
        guard let window = window(front), let frame = rect(read(window, [kAXPositionAttribute, kAXSizeAttribute]), 0) else { return nil }
        let deadline = ContinuousClock.now + .milliseconds(400)
        var queue = [(window, frame)], i = 0, found: [Page] = []
        while i < queue.count {
            guard i < 3000, .now < deadline else { return nil }
            let (node, around) = queue[i]; i += 1
            let v = read(node, [kAXRoleAttribute, kAXPositionAttribute, kAXSizeAttribute, kAXChildrenAttribute, "AXURL", kAXTitleAttribute, kAXDescriptionAttribute])
            // A page can be longer than the part of it that shows, so what is around it counts as well.
            let box = rect(v, 1).flatMap { $0.width > 0 && $0.height > 0 ? $0.intersection(around) : nil } ?? around
            guard let role = v[0] as? String, box.contains(point) else { continue }
            if role == "AXWebArea" { found.append(Page(address: address(v[4]), title: [v[5] as? String, v[6] as? String].compactMap { $0 }.joined(separator: " "))); continue }
            queue += (v[3] as? [AXUIElement] ?? []).prefix(200).map { ($0, box) }
        }
        return found.count == 1 ? found[0] : nil
    }

    /// Whether the browser says that the page in front is still being built. Safari and Chrome both have this on the page itself. False when nobody says anything.
    func loading(_ front: Front) -> Bool {
        var at = cursor(front.pid), area: AXUIElement?
        for _ in 0..<400 {
            guard let node = at else { break }
            let v = read(node, [kAXRoleAttribute, kAXParentAttribute])
            if v[0] as? String == "AXWebArea" { area = node }
            at = v[1].flatMap { CFGetTypeID($0) == AXUIElementGetTypeID() ? ($0 as! AXUIElement) : nil }
        }
        return area.flatMap { copy($0, "AXLoaded") as? NSNumber }?.boolValue == false
    }

    /// The program that would get a click here.
    func owner(_ point: CGPoint) -> pid_t? {
        var found: AXUIElement?
        guard AXUIElementCopyElementAtPosition(system, Float(point.x), Float(point.y), &found) == .success, let found else { return nil }
        return owner(of: found)
    }
    /// Safari shows its pages from a program of their own, so the window around a thing tells whose it is.
    private func owner(of node: AXUIElement) -> pid_t? {
        var at = node, last: pid_t?
        for _ in 0..<400 {
            var pid: pid_t = 0
            guard AXUIElementGetPid(at, &pid) == .success else { break }
            last = pid
            let v = read(at, [kAXRoleAttribute, kAXParentAttribute])
            guard let role = v[0] as? String, role != kAXWindowRole, role != kAXApplicationRole, let up = v[1], CFGetTypeID(up) == AXUIElementGetTypeID() else { break }
            at = up as! AXUIElement
        }
        return last
    }

    private static func main(of app: AXUIElement, _ s: isolated Screen) -> AXUIElement? {
        s.element(app, kAXFocusedWindowAttribute) ?? s.element(app, kAXMainWindowAttribute) ?? s.center(app)
    }

    /// The notifications window. Desktop widgets belong to the same program.
    private func center(_ app: AXUIElement) -> AXUIElement? {
        let all = copy(app, kAXWindowsAttribute) as? [AXUIElement] ?? []
        return all.first { copy($0, kAXTitleAttribute) as? String == "Notification Center" } ?? all.first
    }

    /// Where things are in the window. It changes when the page moves, and says nothing about the content.
    func layout(_ pid: pid_t) -> Int? { layout(Front(pid: pid, name: "", bundle: "")) }
    func layout(_ front: Front) -> Int? {
        guard let window = window(front) else { return nil }
        let deadline = ContinuousClock.now + .milliseconds(120)
        var queue = [window], i = 0, hash = Hasher()
        while i < queue.count, i < 500, .now < deadline {
            let v = read(queue[i], [kAXPositionAttribute, kAXSizeAttribute, kAXChildrenAttribute])
            i += 1
            if let r = rect(v, 0) { hash.combine(Int(r.minX)); hash.combine(Int(r.minY)) }
            queue += (v[2] as? [AXUIElement] ?? []).prefix(60)
        }
        return i > 3 ? hash.finalize() : nil
    }

    /// The biggest part of the window that can scroll: the page of a browser, the text of a document.
    func body(_ front: Front) -> CGRect? {
        guard let window = window(front), let frame = rect(read(window, [kAXPositionAttribute, kAXSizeAttribute]), 0) else { return nil }
        let deadline = ContinuousClock.now + .milliseconds(120)
        var queue = [window], i = 0, best: CGRect?
        while i < queue.count, i < 500, .now < deadline {
            let v = read(queue[i], [kAXRoleAttribute, kAXPositionAttribute, kAXSizeAttribute, kAXChildrenAttribute]); i += 1
            if [kAXScrollAreaRole, "AXWebArea"].contains(v[0] as? String ?? ""), let r = rect(v, 1)?.intersection(frame), !r.isNull, r.width * r.height > (best.map { $0.width * $0.height } ?? 0) { best = r }
            queue += (v[3] as? [AXUIElement] ?? []).prefix(60)
        }
        return best
    }

    /// `texts` adds the words and pictures on the screen after the controls, so Jarvis can point at them. `also` names more roles to list as controls. `deep` leaves nothing out that the window shows, also not what is greyed out.
    func scan(_ front: Front, budget: Duration = .milliseconds(300), texts: Bool = false, also: [String: String] = [:], most: Int = 260, deep: Bool = false) -> Shot? {
        let began = ContinuousClock.now, deadline = began + budget
        let app = AXUIElementCreateApplication(front.pid)
        guard let window = window(front) else { return nil }
        let frame = rect(read(window, [kAXPositionAttribute, kAXSizeAttribute]), 0) ?? .infinite
        var queue: [(AXUIElement, Bool, Int?)] = [(window, true, nil)], webs: [Bool] = [false]
        if let bar = element(app, kAXMenuBarAttribute) {
            for item in children(bar).dropFirst() {
                queue.append((item, false, nil))
                // An open menu hangs below its selected title.
                if (copy(item, kAXSelectedAttribute) as? Bool) == true { queue += children(item).map { ($0, false, nil) } }
            }
        }
        // A menu opened with the right button can hang directly under the app.
        for kid in children(app) where copy(kid, kAXRoleAttribute) as? String == kAXMenuRole { queue.append((kid, false, nil)) }
        if let extras = element(app, "AXExtrasMenuBar") { queue += children(extras).map { ($0, false, nil) } }
        let finder = front.bundle == "com.apple.finder"
        var items: [Item] = [], plain: [Item] = [], index = 0, page: Page?, web = false
        while index < queue.count, index < (deep ? 20000 : most > 1000 ? 9000 : texts ? 6000 : 3000), items.count < most, .now < deadline {
            // Everything that came in since the last turn hangs under the thing read last.
            while webs.count < queue.count { webs.append(web) }
            let (node, inWindow, outer) = queue[index]
            var row = outer
            web = webs[index]
            index += 1
            let v = read(node, Self.keys)
            guard let role = v[0] as? String else { continue }
            if role == "AXWebArea" { web = true }
            if page == nil, role == "AXWebArea" { page = Page(address: address(copy(node, "AXURL")), title: [v[2] as? String, v[3] as? String].compactMap { $0 }.joined(separator: " ")) }
            let box = rect(v, 5)
            if inWindow, index > 1, let box, box.width > 0, box.height > 0, !box.intersects(frame), role != kAXMenuRole, role != kAXSheetRole { continue }
            if let kind = Self.kinds[role] ?? also[role] ?? ((v[1] as? String)?.hasPrefix("AXNotificationCenter") == true ? "notification" : nil), let box, box.width > 2, box.height > 2, deep || (v[4] as? Bool) != false {
                items.append(Item(target: target(node, role: role, kind: kind, values: v, box: box, files: finder), element: node, row: row, inPage: web))
                if kind == "row" { row = items.count - 1 }
            } else if texts || finder, plain.count < (deep ? 4000 : 400), let box, box.width > 2, box.height > 2, let found = said(node, role: role, values: v, files: finder), texts || found.icon {
                plain.append(Item(target: Target(role: found.icon ? "icon" : "text", label: Safety.brief(found.text, 200), rect: box), element: node, row: row, inPage: web))
            }
            if role == kAXMenuBarItemRole || role == kAXStaticTextRole || role == kAXTextFieldRole || role == kAXTextAreaRole { continue }
            if role == kAXTableRole || role == kAXOutlineRole, let rows = copy(node, kAXVisibleRowsAttribute) as? [AXUIElement], !rows.isEmpty {
                queue += rows.prefix(200).map { ($0, inWindow, row) }
            } else if let kids = v[7] as? [AXUIElement] {
                queue += kids.prefix(deep ? 5000 : 400).map { ($0, inWindow && role != kAXMenuRole, row) }
            }
        }
        let took = began.duration(to: .now)
        return Shot(pid: front.pid, app: front.name, bundle: front.bundle, window: frame, items: items + plain,
                    complete: index == queue.count, ms: took.ms, win: Win(element: window), page: page)
    }

    /// The app that gets the keys right now, straight from macOS. The usual list of running apps can be a moment behind.
    func typing() -> pid_t? {
        guard let app = element(system, kAXFocusedApplicationAttribute) else { return nil }
        var pid: pid_t = 0
        return AXUIElementGetPid(app, &pid) == .success ? pid : nil
    }

    func focus(_ pid: pid_t) -> Target? {
        guard let node = element(AXUIElementCreateApplication(pid), kAXFocusedUIElementAttribute) else { return nil }
        return current(node)
    }

    /// The words the owner has selected, for "make this nicer" and "what does this mean". Never from a password field.
    func selected(_ pid: pid_t) -> String? { element(AXUIElementCreateApplication(pid), kAXFocusedUIElementAttribute).flatMap { selected(in: $0) } }
    func selected(in node: AXUIElement, most: Int = 6000) -> String? {
        guard let field = current(node), copy(node, kAXSubroleAttribute) as? String != kAXSecureTextFieldSubrole else { return nil }
        if let s = (copy(node, kAXSelectedTextAttribute) as? String)?.trimmed, !s.isEmpty { return Safety.guarded(field, s) ? nil : String(s.prefix(most)) }
        // In a web page the page knows it, not the thing with the cursor.
        var at: AXUIElement? = node
        for _ in 0..<60 {
            guard let n = at else { return nil }
            if copy(n, kAXRoleAttribute) as? String == "AXWebArea" {
                var out: CFTypeRef?
                guard let range = copy(n, "AXSelectedTextMarkerRange"), AXUIElementCopyParameterizedAttributeValue(n, "AXStringForTextMarkerRange" as CFString, range, &out) == .success,
                      let s = (out as? String)?.trimmed, !s.isEmpty, !Safety.guarded(field, s) else { return nil }
                return String(s.prefix(most))
            }
            at = element(n, kAXParentAttribute)
        }
        return nil
    }

    /// Every command of an app: its name, whether it can be used now, its keys, whether it is ticked, and what is inside it. Nothing opens for this. Without the Apple menu, which belongs to the Mac.
    /// Of a browser only its own commands, not the pages somebody opened. Without `lists` the menus that hold such pages are left out altogether.
    func menus(_ pid: pid_t, browser: Bool = false, lists: Bool = true, most: Int = 2500) -> [[String: Any]] {
        guard let bar = element(AXUIElementCreateApplication(pid), kAXMenuBarAttribute) else { return [] }
        var left = most
        let end = ContinuousClock.now + .milliseconds(2500)
        func inside(_ node: AXUIElement, _ depth: Int, _ top: String) -> [[String: Any]] {
            var out: [[String: Any]] = []
            for kid in children(node) {
                guard left > 0, ContinuousClock.now < end else { break }
                let v = read(kid, [kAXRoleAttribute, kAXTitleAttribute, kAXEnabledAttribute, kAXMenuItemCmdCharAttribute, kAXMenuItemCmdModifiersAttribute, kAXMenuItemMarkCharAttribute, kAXChildrenAttribute, kAXMenuItemCmdVirtualKeyAttribute])
                if v[0] as? String == kAXMenuRole { out += inside(kid, depth, top); continue }
                guard let name = (v[1] as? String)?.trimmed, !name.isEmpty else { continue }
                left -= 1
                var row: [String: Any] = ["n": name]
                if v[2] as? Bool == false { row["off"] = true }
                if let k = Keys.name(v[3] as? String ?? "", code: v[7] as? Int, modifiers: v[4] as? Int ?? 0) { row["k"] = k }
                if browser, !Policy.isCommand(name, in: top, key: row["k"] != nil) { continue }
                if let m = (v[5] as? String)?.trimmed, !m.isEmpty { row["on"] = true }
                if depth < 3, !(v[6] as? [AXUIElement] ?? []).isEmpty { let more = inside(kid, depth + 1, top); if !more.isEmpty { row["in"] = more } }
                out.append(row)
            }
            return out
        }
        return children(bar).dropFirst().compactMap { top in
            guard let name = (copy(top, kAXTitleAttribute) as? String)?.trimmed, !name.isEmpty, lists || !browser || Policy.isCommand("", in: name, key: false) else { return nil }
            return ["n": name, "in": inside(top, 1, name)]
        }
    }
    /// The same control read again, so a stale or renamed control never gets a click.
    func current(_ node: AXUIElement) -> Target? {
        let v = read(node, Self.keys)
        guard let role = v[0] as? String else { return nil }
        return target(node, role: role, kind: Self.kinds[role] ?? ((v[1] as? String)?.hasPrefix("AXNotificationCenter") == true ? "notification" : role), values: v, box: rect(v, 5) ?? .zero)
    }

    /// The same thing read once more, the way it was read for the list.
    func again(_ it: Item, files: Bool) -> Target? {
        let v = read(it.element, Self.keys)
        guard let role = v[0] as? String else { return nil }
        if it.target.role == "icon" || it.target.role == "text" {
            guard let found = said(it.element, role: role, values: v, files: files) else { return nil }
            return Target(role: found.icon ? "icon" : "text", label: Safety.brief(found.text, 200), rect: rect(v, 5) ?? .zero)
        }
        return target(it.element, role: role, kind: Self.kinds[role] ?? it.target.role, values: v, box: rect(v, 5) ?? .zero, files: files)
    }

    enum Hit { case clear, covered, otherApp }
    func hit(_ node: AXUIElement, at point: CGPoint, pid: pid_t) -> Hit {
        var found: AXUIElement?
        guard AXUIElementCopyElementAtPosition(system, Float(point.x), Float(point.y), &found) == .success, var walk = found else { return .covered }
        let owner = owner(of: walk)
        if owner == getpid() { return .covered }
        guard owner == pid else { return .otherApp }
        for _ in 0..<12 {
            if CFEqual(walk, node) { return .clear }
            guard let up = element(walk, kAXParentAttribute) else { break }
            walk = up
        }
        // Some apps only tell which part of the window was hit. When that part holds the control, nothing else lies over it.
        var up = element(node, kAXParentAttribute)
        for _ in 0..<12 { guard let u = up else { break }; if CFEqual(u, found) { return .clear }; up = element(u, kAXParentAttribute) }
        return .covered
    }

    /// What is under a point: a control the owner can use, and the words there. Never what is inside a text field.
    func under(_ point: CGPoint, pid: pid_t) -> (item: Item?, text: String)? {
        var found: AXUIElement?
        guard AXUIElementCopyElementAtPosition(system, Float(point.x), Float(point.y), &found) == .success, var walk = found else { return nil }
        var owner: pid_t = 0
        AXUIElementGetPid(walk, &owner)
        guard owner == pid else { return nil }
        var text = "", item: Item?
        for _ in 0..<6 {
            let v = read(walk, Self.keys)
            guard let role = v[0] as? String, role != kAXWindowRole, role != "AXWebArea" else { break }
            let typed = [kAXTextFieldRole, kAXTextAreaRole, kAXComboBoxRole].contains(role)
            if text.isEmpty, !typed {
                let own = role == kAXStaticTextRole ? copy(walk, kAXValueAttribute) as? String : nil
                text = [own, v[2] as? String, v[3] as? String].lazy.compactMap { $0?.trimmed }.first { !$0.isEmpty } ?? ""
            }
            if let kind = Self.kinds[role], let box = rect(v, 5), box.width > 2, box.height > 2 {
                item = Item(target: target(walk, role: role, kind: kind, values: v, box: box), element: walk); break
            }
            guard let up = element(walk, kAXParentAttribute) else { break }
            walk = up
        }
        return item == nil && text.isEmpty ? nil : (item, String(text.prefix(300)))
    }

    func title(_ pid: pid_t) -> String {
        element(AXUIElementCreateApplication(pid), kAXFocusedWindowAttribute).flatMap { copy($0, kAXTitleAttribute) as? String } ?? ""
    }

    func title(_ front: Front) -> String { window(front).flatMap { copy($0, kAXTitleAttribute) as? String } ?? "" }

    /// The cursor is in a search field that still holds an earlier search.
    func oldSearch(_ pid: pid_t) -> Bool {
        guard let node = element(AXUIElementCreateApplication(pid), kAXFocusedUIElementAttribute), copy(node, kAXSubroleAttribute) as? String == kAXSearchFieldSubrole else { return false }
        return (copy(node, kAXValueAttribute) as? String)?.isEmpty == false
    }

    /// Whether words stand in a box that a button or Return could send. When the window cannot be read, it says yes.
    func drafting(_ pid: pid_t) -> Bool {
        guard let shot = scan(Front(pid: pid, name: "", bundle: ""), budget: .milliseconds(700), most: 1500) else { return true }
        return !shot.complete || shot.items.contains { it in
            guard it.target.isField, shot.page == nil || it.inPage, Safety.box(it.target), !Safety.looksUp(it.target) else { return false }
            let words = (copy(it.element, kAXValueAttribute) as? String ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
            // "100 %" in a zoom field is no message.
            return it.target.role == "textarea" ? !words.isEmpty : words.contains { $0.isLetter || !$0.isASCII }
        }
    }

    /// True when the window in front asks whether to save. There "Delete" and command D throw the work away.
    func asksToSave(_ pid: pid_t) -> Bool {
        guard let shot = scan(Front(pid: pid, name: "", bundle: "")) else { return false }
        return Safety.losesWork(shot.items.filter { $0.target.role == "button" }.map(\.target.label))
    }

    /// Everything a question has to tell and to compare: the window, the page, the text fields with what they hold, and who the open chat is with.
    /// WhatsApp and others say that on the button for a call.
    func moment(_ front: Front, browser: Bool, budget: Int = 700, leave: Bool = false) -> Moment? {
        guard let shot = scan(Front(pid: front.pid, name: "", bundle: ""), budget: .milliseconds(budget), most: 1500), let win = shot.win else { return nil }
        let fields = shot.items.filter { $0.target.isField && (shot.page == nil || $0.inPage) }.map { ($0.target, copy($0.element, kAXValueAttribute) as? String ?? "") }
        let names = Set(shot.items.compactMap { Safety.partner($0.target.label) }), who = names.count == 1 ? names.first : nil, address = page(front)?.address ?? shot.page?.address
        return Moment(win: win, scene: Scene(address: address, title: copy(win.element, kAXTitleAttribute) as? String ?? "", partner: who, fields: fields, browser: browser), fields: fields, partner: who, address: address, whole: shot.complete, leave: leave && shot.targets.contains(where: Safety.permission))
    }

    /// The box in front that wants an answer: a sheet, a dialog, an alert inside a page, or a window with a button that Return presses. Nil when there is none.
    func choice(_ front: Front) -> Choice? {
        guard let window = window(front) else { return nil }
        var at = cursor(front.pid)
        for _ in 0..<40 {
            guard let n = at else { break }
            let v = read(n, [kAXRoleAttribute, kAXSubroleAttribute, kAXParentAttribute])
            if v[0] as? String == kAXSheetRole || v[0] as? String == kAXWindowRole { break }
            if ["AXApplicationDialog", "AXApplicationAlertDialog"].contains(v[1] as? String ?? "") { return inside(n, web: true).choice }
            at = v[2].flatMap { CFGetTypeID($0) == AXUIElementGetTypeID() ? ($0 as! AXUIElement) : nil }
        }
        var box = window
        while let sheet = children(box).first(where: { copy($0, kAXRoleAttribute) as? String == kAXSheetRole }) { box = sheet }
        let main = element(box, kAXDefaultButtonAttribute) ?? element(window, kAXDefaultButtonAttribute)
        guard !CFEqual(box, window) || main != nil || copy(window, kAXModalAttribute) as? Bool == true || [kAXDialogSubrole, kAXSystemDialogSubrole].contains(copy(window, kAXSubroleAttribute) as? String ?? "") else { return nil }
        return inside(box, main: main.flatMap { current($0)?.label }).choice
    }
    /// The other names that a press here goes by: a word or picture inside a button presses the button, and a button can call itself something else than what is written on it.
    func names(_ node: AXUIElement) -> [Target] {
        let kinds: Set<String> = [kAXButtonRole, kAXCheckBoxRole, kAXRadioButtonRole, "AXLink", kAXPopUpButtonRole, kAXMenuButtonRole, kAXMenuItemRole]
        var at = node
        for _ in 0..<6 {
            let v = read(at, Self.keys)
            guard let role = v[0] as? String, ![kAXWindowRole, kAXSheetRole, "AXWebArea", kAXRowRole].contains(role) else { return [] }
            if kinds.contains(role) {
                let t = target(at, role: role, kind: Self.kinds[role] ?? role, values: v, box: rect(v, 5) ?? .zero)
                var left = 8, all: [String] = []
                for s in [t.label, v[2] as? String, v[3] as? String, text(inside: v[7] as? [AXUIElement] ?? [], left: &left)] { if let s = s?.trimmed, !s.isEmpty, !all.contains(s) { all.append(s) } }
                return all.map { Target(role: t.role, label: Safety.brief($0), rect: t.rect) }
            }
            guard let up = element(at, kAXParentAttribute) else { return [] }
            at = up
        }
        return []
    }
    func names(at point: CGPoint) -> [Target] { thing(at: point).map(names) ?? [] }
    private func thing(at point: CGPoint) -> AXUIElement? {
        var found: AXUIElement?
        return AXUIElementCopyElementAtPosition(system, Float(point.x), Float(point.y), &found) == .success ? found : nil
    }

    /// Whether both places are in one and the same window or sheet. Not known counts as no.
    func together(_ a: CGPoint, _ b: CGPoint) -> Bool {
        func box(_ p: CGPoint) -> Win? {
            guard var at = thing(at: p) else { return nil }
            for _ in 0..<400 {
                let v = read(at, [kAXRoleAttribute, kAXParentAttribute])
                if let role = v[0] as? String, role == kAXWindowRole || role == kAXSheetRole { return Win(element: at) }
                guard let up = v[1], CFGetTypeID(up) == AXUIElementGetTypeID() else { return nil }
                at = up as! AXUIElement
            }
            return nil
        }
        guard let one = box(a) else { return false }
        return box(b) == one
    }

    /// The menu command behind some keys, such as "Mailbox > Erase Junk Mail": its name tells what they do. The menus are read once for each app, and again after ten minutes.
    func command(_ pid: pid_t, browser: Bool, _ keys: [String]) -> String? {
        if behind[pid].map({ $0.at.duration(to: .now) > .seconds(600) }) ?? true {
            var all: [String: String] = [:]
            func add(_ rows: [[String: Any]], _ path: String) {
                for r in rows {
                    let name = path + (path.isEmpty ? "" : " > ") + (r["n"] as? String ?? "")
                    if let k = r["k"] as? String, all[k] == nil || Safety.risky(name) { all[k] = name }
                    add(r["in"] as? [[String: Any]] ?? [], name)
                }
            }
            add(menus(pid, browser: browser, lists: false), "")
            behind = behind.filter { $0.value.at.duration(to: .now) < .seconds(600) }; behind[pid] = (.now, all)
        }
        return behind[pid]?.all[Keys.written(keys)]
    }
    private var behind: [pid_t: (at: ContinuousClock.Instant, all: [String: String])] = [:]

    /// The words around a button that only says OK or Continue: of the box it sits in, or of the card on a page. So the question can tell what it agrees to.
    func around(_ node: AXUIElement, _ label: String) -> String {
        var at = node, best = Choice(buttons: [], main: nil, says: [])
        for _ in 0..<12 {
            guard let up = element(at, kAXParentAttribute), let role = copy(up, kAXRoleAttribute) as? String, role != kAXApplicationRole else { break }
            at = up
            let (now, texts) = inside(at)
            if texts > 30 { break }     // that is no card any more, it is the whole page
            best = now
            if [kAXWindowRole, kAXSheetRole, "AXWebArea"].contains(role) || ["AXApplicationDialog", "AXApplicationAlertDialog"].contains(copy(at, kAXSubroleAttribute) as? String ?? "") { break }
        }
        return best.said(to: label)
    }
    func around(at point: CGPoint, _ label: String) -> String { thing(at: point).map { around($0, label) } ?? "" }
    /// What the box says that a button stands in, when that box wants an answer. Empty for a button of the app or page itself. "Delete" there is no small thing, or nobody would ask.
    func boxed(_ node: AXUIElement) -> String {
        var at = node
        for _ in 0..<40 {
            guard let up = element(at, kAXParentAttribute) else { break }
            at = up
            let v = read(at, [kAXRoleAttribute, kAXSubroleAttribute]), role = v[0] as? String ?? "", sub = v[1] as? String ?? ""
            if [kAXSheetRole, kAXPopoverRole].contains(role) || ["AXApplicationDialog", "AXApplicationAlertDialog"].contains(sub) { return inside(at).choice.told }
            if role == kAXWindowRole {
                let c = inside(at).choice
                if element(at, kAXDefaultButtonAttribute) != nil || copy(at, kAXModalAttribute) as? Bool == true || [kAXDialogSubrole, kAXSystemDialogSubrole].contains(sub) || c.buttons.contains(where: { ["cancel", "no"].contains(Router.key($0)) }) { return c.told }
            }
            if [kAXWindowRole, "AXWebArea"].contains(role) { break }
        }
        // Some draw their box into the page and tell nobody. What it says gives it away.
        let near = around(node, "")
        return Safety.final(near) ? near : ""
    }
    func boxed(at point: CGPoint) -> String { thing(at: point).map(boxed) ?? "" }
    private func inside(_ box: AXUIElement, main: String? = nil, web: Bool = false) -> (choice: Choice, texts: Int) {
        let deadline = ContinuousClock.now + .milliseconds(150)
        var queue = [box], i = 0, buttons: [String] = [], says: [String] = []
        while i < queue.count, i < 400, says.count < 40, .now < deadline {
            let node = queue[i], v = read(node, Self.keys); i += 1
            guard let role = v[0] as? String else { continue }
            if role == kAXButtonRole { let t = target(node, role: role, kind: "button", values: v, box: .zero); if t.role == "button", !t.label.isEmpty { buttons.append(t.label) }; continue }
            if role == kAXStaticTextRole || role == "AXHeading", let s = said(node, role: role, values: v, files: false)?.text { says.append(s); continue }
            if [kAXTextFieldRole, kAXTextAreaRole, kAXMenuRole, kAXPopUpButtonRole].contains(role) { continue }
            queue += (v[7] as? [AXUIElement] ?? []).prefix(100)
        }
        return (Choice(buttons: buttons, main: main, says: says, web: web), says.count)
    }

    /// The entry of an open menu that Return would choose. When the app does not say which one is marked, all that would ask. Nil when no menu is open.
    func marked(_ pid: pid_t) -> [String]? {
        let app = AXUIElementCreateApplication(pid)
        var open = children(app).filter { copy($0, kAXRoleAttribute) as? String == kAXMenuRole }
        if let bar = element(app, kAXMenuBarAttribute) { open += children(bar).filter { copy($0, kAXSelectedAttribute) as? Bool == true }.flatMap(children) }
        // The list of a pop-up button hangs below the button, and the marked entry has the cursor.
        if let up = cursor(pid).flatMap({ element($0, kAXParentAttribute) }), copy(up, kAXRoleAttribute) as? String == kAXMenuRole { open.append(up) }
        guard !open.isEmpty else { return nil }
        func mark(_ menu: AXUIElement, _ depth: Int = 0) -> String? {
            let one = children(menu).first { copy($0, kAXSelectedAttribute) as? Bool == true } ?? (copy(menu, kAXSelectedChildrenAttribute) as? [AXUIElement])?.first
            guard let one, depth < 6 else { return nil }
            return children(one).lazy.filter { self.copy($0, kAXRoleAttribute) as? String == kAXMenuRole }.compactMap { mark($0, depth + 1) }.first ?? current(one)?.label ?? ""
        }
        if let name = open.lazy.compactMap({ mark($0) }).first { return [name] }
        return open.flatMap(children).prefix(60).compactMap { current($0)?.label }.filter { Safety.check(.click(1), target: Target(role: "menuitem", label: $0), focus: nil, bundle: "menu") != .allow }
    }

    /// The file a thing in Finder stands for. The name on the screen can leave out which kind it is.
    func file(_ node: AXUIElement) -> String? {
        var queue = [node], i = 0
        while i < queue.count, i < 16 {
            let v = read(queue[i], ["AXURL", kAXChildrenAttribute]); i += 1
            if let a = address(v[0]), let u = URL(string: a), u.isFileURL { return u.lastPathComponent }
            queue += (v[1] as? [AXUIElement] ?? []).prefix(8)
        }
        return nil
    }
    func file(at point: CGPoint) -> String? { thing(at: point).flatMap { file($0) ?? element($0, kAXParentAttribute).flatMap(file) } }
    /// The files that are chosen in Finder.
    func picked(_ pid: pid_t) -> [String] {
        guard let node = cursor(pid) else { return [] }
        let rows = [kAXSelectedRowsAttribute, kAXSelectedChildrenAttribute, kAXSelectedCellsAttribute].lazy.compactMap { self.copy(node, $0) as? [AXUIElement] }.first { !$0.isEmpty } ?? [node]
        return rows.prefix(50).map { file($0) ?? current($0)?.label ?? "" }
    }

    /// What the window says, in reading order, for a request that needs an answer. Never text fields.
    /// `typed` also gives what stands in text fields, for "what does this note say". Never password fields. `whole` also gives what is further down the page.
    func words(_ front: Front, typed: Bool = false, most: Int = 90, whole: Bool = false) -> [String] {
        guard let window = window(front) else { return [] }
        return words(in: window, typed: typed, most: most, whole: whole)
    }
    func words(in window: AXUIElement, typed: Bool, most: Int, whole: Bool) -> [String] {
        let deadline = ContinuousClock.now + .milliseconds(whole ? 3000 : 700)
        let frame = rect(read(window, [kAXPositionAttribute, kAXSizeAttribute]), 0) ?? .infinite
        var stack = [window], out: [String] = [], seen = Set<String>(), count = 0
        while let node = stack.popLast(), count < (whole ? 40000 : 4000), out.count < most, .now < deadline {
            count += 1
            let v = read(node, [kAXRoleAttribute, kAXTitleAttribute, kAXDescriptionAttribute, kAXPositionAttribute, kAXSizeAttribute, kAXChildrenAttribute])
            guard let role = v[0] as? String else { continue }
            // Never a password, a code or a card number, also when the page shows it in an ordinary field.
            if typed, [kAXTextFieldRole, kAXTextAreaRole, kAXComboBoxRole].contains(role), let field = current(node),
               let s = (copy(node, kAXValueAttribute) as? String)?.trimmed, !s.isEmpty, !Safety.guarded(field, s), seen.insert(s).inserted { out.append(String(s.prefix(whole ? 40000 : 4000))) }
            guard ![kAXTextFieldRole, kAXTextAreaRole, kAXComboBoxRole, kAXMenuRole].contains(role) else { continue }
            if !whole, count > 1, let box = rect(v, 3), box.width > 0, box.height > 0, !box.intersects(frame) { continue }
            let value = role == kAXStaticTextRole || role == kAXValueIndicatorRole ? copy(node, kAXValueAttribute) as? String : nil
            for s in [value, v[1] as? String, v[2] as? String] { if let s = s?.trimmed, s.count > 1, seen.insert(s).inserted, !Safety.guarded(Target(role: "text", label: ""), s) { out.append(s) } }
            stack += (v[5] as? [AXUIElement] ?? []).prefix(whole ? 3000 : 300).reversed()
        }
        return out
    }

    /// `sent`: it may have been pressed. macOS answers "failure" to about every second press that went through, and nothing in time when a page opens a question.
    /// Only `no` is certain, so only then it may be tried another way. Anything else could press twice.
    enum Pressed { case yes, sent, no }
    func press(_ node: AXUIElement) -> Pressed {
        switch AXUIElementPerformAction(node, kAXPressAction as CFString) {
        case .success: return .yes
        case .actionUnsupported, .attributeUnsupported, .notImplemented, .invalidUIElement, .illegalArgument, .apiDisabled: return .no
        default: return .sent
        }
    }
    /// Whether the cursor is in this very thing.
    func holds(_ node: AXUIElement, _ pid: pid_t) -> Bool { cursor(pid).map { CFEqual($0, node) } ?? false }
    /// What stands in a text field. Nil for everything else, and when the app does not say.
    func written(_ node: AXUIElement) -> String? {
        guard let t = current(node), ["textarea", "field"].contains(t.role) else { return nil }
        return copy(node, kAXValueAttribute) as? String
    }
    /// Whether a thing stands in a box of its own: a sheet, a popover, a dialog in a page. When nobody can tell, it does.
    func inBox(_ node: AXUIElement) -> Bool {
        var at = node
        for _ in 0..<400 {
            let v = read(at, [kAXRoleAttribute, kAXSubroleAttribute, kAXParentAttribute])
            guard let role = v[0] as? String, ![kAXSheetRole, kAXPopoverRole].contains(role), !["AXApplicationDialog", "AXApplicationAlertDialog"].contains(v[1] as? String ?? "") else { return true }
            if role == kAXWindowRole { return false }
            guard let up = v[2], CFGetTypeID(up) == AXUIElementGetTypeID() else { return true }
            at = up as! AXUIElement
        }
        return true
    }
    /// Whether a thing stands in the list at the left side of a page: in its navigation, or in a part that calls itself a sidebar.
    func listed(_ node: AXUIElement, in window: CGRect) -> Bool {
        guard let r = rect(read(node, [kAXPositionAttribute, kAXSizeAttribute]), 0), r.midX < window.minX + window.width * 0.45 else { return false }
        var at = node
        for _ in 0..<400 {
            guard let up = element(at, kAXParentAttribute) else { return false }
            at = up
            let v = read(at, [kAXRoleAttribute, kAXSubroleAttribute, kAXTitleAttribute, kAXDescriptionAttribute])
            if v[0] as? String == kAXWindowRole { return false }
            if v[1] as? String == "AXLandmarkNavigation" || [v[2], v[3]].contains(where: { ($0 as? String)?.localizedCaseInsensitiveContains("sidebar") == true }) { return true }
        }
        return false
    }
    /// Where a link leads, also one that stands inside a row. Nil when there is none.
    func leads(_ node: AXUIElement) -> String? {
        var queue = [node], i = 0
        while i < queue.count, i < 16 {
            let v = read(queue[i], [kAXRoleAttribute, "AXURL", kAXChildrenAttribute]); i += 1
            if v[0] as? String == "AXLink", let a = address(v[1]), !a.isEmpty { return a }
            queue += (v[2] as? [AXUIElement] ?? []).prefix(8)
        }
        return nil
    }
    /// Puts the cursor into a text field, without the mouse.
    func enter(_ node: AXUIElement, _ pid: pid_t) async -> Bool {
        guard AXUIElementSetAttributeValue(node, kAXFocusedAttribute as CFString, kCFBooleanTrue) == .success else { return false }
        for _ in 0..<12 { if let now = cursor(pid), CFEqual(now, node) { return true }; try? await sleepMS(20) }
        return false
    }

    // MARK: more ways to see and act

    /// Where the given controls are now. Nil for one that is gone.
    func rects(_ items: [Item]) -> [CGRect?] { items.map { rect(read($0.element, [kAXPositionAttribute, kAXSizeAttribute]), 0) } }

    struct Spot: Sendable { let pid: pid_t, role, label, help: String, rect: CGRect }
    /// What is under a point: the nearest thing there that has a name. Never what stands in a text field.
    func at(_ point: CGPoint) -> Spot? {
        var found: AXUIElement?, pid: pid_t = 0
        guard AXUIElementCopyElementAtPosition(system, Float(point.x), Float(point.y), &found) == .success, var walk = found, AXUIElementGetPid(walk, &pid) == .success else { return nil }
        var first: Spot?
        for _ in 0..<8 {
            let v = read(walk, Self.keys)
            guard let role = v[0] as? String, role != kAXWindowRole, role != "AXWebArea", role != kAXApplicationRole else { break }
            let t = target(walk, role: role, kind: Self.kinds[role] ?? (role == kAXImageRole ? "icon" : role == kAXStaticTextRole ? "text" : role), values: v, box: rect(v, 5) ?? .zero)
            let label = t.label.isEmpty && role == kAXStaticTextRole ? (copy(walk, kAXValueAttribute) as? String ?? "") : t.label
            let spot = Spot(pid: pid, role: t.role, label: String(label.prefix(300)), help: v[9] as? String ?? "", rect: t.rect)
            if first == nil { first = spot }
            if !spot.label.isEmpty { return spot }
            guard let up = element(walk, kAXParentAttribute) else { break }
            walk = up
        }
        return first
    }

    /// All that a quick press has to know about a place: whose it is, what it is, the names it goes by, and the web pages around it. `page` is the part of the window the outermost page fills, `box` the window or the sheet all of it is in.
    struct Under: Sendable { var owner: pid_t = 0, role = "", label = "", names: [Target] = [], pages: [Page] = [], page: CGRect?, box: Win? }
    /// The same answers as `owner`, `at`, `names(at:)` and `pages(at:)`, all about one and the same thing, because the reflex asks before every press.
    func below(_ point: CGPoint) -> Under? {
        var found: AXUIElement?
        guard AXUIElementCopyElementAtPosition(system, Float(point.x), Float(point.y), &found) == .success, var at = found else { return nil }
        var out = Under(names: names(at)), naming = true, whole = false
        for n in 0..<400 {
            guard AXUIElementGetPid(at, &out.owner) == .success else { return nil }
            let v = read(at, [kAXRoleAttribute, kAXParentAttribute, "AXURL", kAXTitleAttribute, kAXDescriptionAttribute, kAXPositionAttribute, kAXSizeAttribute])
            guard let role = v[0] as? String else { break }
            whole = role == kAXWindowRole || role == kAXApplicationRole
            if out.box == nil, role == kAXWindowRole || role == kAXSheetRole { out.box = Win(element: at) }
            // Whatever a text field is called and whatever is around it, a click there puts the cursor into it.
            if [kAXTextFieldRole, kAXTextAreaRole, kAXComboBoxRole].contains(role) { out.names.append(Target(role: "field", label: "")) }
            if role == "AXWebArea" { out.pages.append(Page(address: address(v[2]), title: [v[3] as? String, v[4] as? String].compactMap { $0 }.joined(separator: " "))); out.page = rect(v, 5) }
            else if let page = out.page, let box = rect(v, 5), box.width > 0, box.height > 0 { out.page = page.intersection(box) }
            naming = naming && !whole && n < 8 && role != "AXWebArea"
            if naming {
                let k = read(at, Self.keys), t = target(at, role: role, kind: Self.kinds[role] ?? (role == kAXImageRole ? "icon" : role == kAXStaticTextRole ? "text" : role), values: k, box: .zero)
                if n == 0 { out.role = t.role }
                out.label = String((t.label.isEmpty && role == kAXStaticTextRole ? copy(at, kAXValueAttribute) as? String ?? "" : t.label).prefix(300))
                if !out.label.isEmpty { out.role = t.role; naming = false }
            }
            guard !whole, let up = v[1], CFGetTypeID(up) == AXUIElementGetTypeID() else { break }
            at = up as! AXUIElement
        }
        // Without the window at the end nobody can tell which page this is.
        if !whole { out.pages.append(Page(address: nil, title: "")) }
        return out
    }

    /// `found` gives the names as they stand in the menu. "Empty" is enough to find "Empty Bin…", so only the full name tells what it does.
    enum Menu: @unchecked Sendable { case found(AXUIElement, [String]), off(String), missing(String, [String]) }
    /// A menu command by its path, such as File, Export. It is chosen without opening the menu on the screen.
    func menu(_ pid: pid_t, _ path: [String]) -> Menu {
        guard var node = element(AXUIElementCreateApplication(pid), kAXMenuBarAttribute) else { return .missing(path[0], []) }
        var names: [String] = []
        for (i, name) in path.enumerated() {
            var kids = children(node)
            if i > 0 { kids = kids.flatMap { copy($0, kAXRoleAttribute) as? String == kAXMenuRole ? children($0) : [$0] } }
            let named = kids.map { (node: $0, title: copy($0, kAXTitleAttribute) as? String ?? "") }.filter { !$0.title.isEmpty }
            let want = Router.key(name), exact = named.filter { Router.key($0.title) == want }, near = named.filter { Router.key($0.title).hasPrefix(want) }
            guard let hit = exact.first ?? (near.count == 1 ? near.first : nil) else { return .missing(name, named.map(\.title)) }
            if copy(hit.node, kAXEnabledAttribute) as? Bool == false { return .off(hit.title) }
            node = hit.node; names.append(hit.title)
        }
        return .found(node, names)
    }

    /// Moves and sizes the window.
    func put(_ front: Front, _ r: CGRect) -> CGRect? {
        guard let w = window(front) else { return nil }
        var p = r.origin, s = r.size
        guard let at = AXValueCreate(.cgPoint, &p), let size = AXValueCreate(.cgSize, &s) else { return nil }
        AXUIElementSetAttributeValue(w, kAXSizeAttribute as CFString, size)
        AXUIElementSetAttributeValue(w, kAXPositionAttribute as CFString, at)
        AXUIElementSetAttributeValue(w, kAXSizeAttribute as CFString, size)
        return rect(read(w, [kAXPositionAttribute, kAXSizeAttribute]), 0)
    }

    /// Puts one window or all windows of an app in the Dock. Gives back how many went.
    func minimize(_ f: Front, all: Bool) -> Int {
        let list = all ? copy(AXUIElementCreateApplication(f.pid), kAXWindowsAttribute) as? [AXUIElement] ?? [] : [window(f)].compactMap { $0 }
        return list.filter { copy($0, kAXMinimizedAttribute) as? Bool == false && AXUIElementSetAttributeValue($0, kAXMinimizedAttribute as CFString, kCFBooleanTrue) == .success }.count
    }

    /// The names of what macOS tells about one control, to learn how an app is built. Values only for a few harmless ones.
    func anatomy(_ node: AXUIElement) -> [String: String] {
        var names: CFArray?, out: [String: String] = [:]
        AXUIElementCopyAttributeNames(node, &names)
        for name in names as? [String] ?? [] {
            out[name] = ["AXRole", "AXSubrole", "AXTitle", "AXDescription", "AXHelp", "AXIdentifier", "AXRoleDescription", "AXFilename", "AXURL", "AXSelected", "AXEnabled"].contains(name) ? String("\(copy(node, name) ?? "" as AnyObject)".prefix(120)) : "…"
        }
        AXUIElementCopyActionNames(node, &names)
        out["actions"] = (names as? [String] ?? []).joined(separator: " ")
        out["inside"] = children(node).prefix(12).map { copy($0, kAXRoleAttribute) as? String ?? "?" }.joined(separator: " ")
        return out
    }

    // MARK: reading

    /// Words or a picture with a name, that is no control.
    private func said(_ node: AXUIElement, role: String, values v: [AnyObject?], files: Bool) -> (text: String, icon: Bool)? {
        func first(_ all: [String?]) -> String? { all.lazy.compactMap { $0?.trimmed }.first { $0.count > 0 } }
        switch role {
        case kAXStaticTextRole: return first([copy(node, kAXValueAttribute) as? String, v[2] as? String, v[3] as? String]).map { ($0, false) }
        case kAXImageRole, "AXDockItem": return first([v[2] as? String, v[3] as? String, copy(node, "AXFilename") as? String]).map { ($0, true) }
        case "AXHeading": return first([v[2] as? String, v[3] as? String]).map { ($0, false) }
        default: return nil
        }
    }

    private func target(_ node: AXUIElement, role: String, kind: String, values v: [AnyObject?], box: CGRect, files: Bool = false) -> Target {
        var kind = kind
        switch v[1] as? String {
        case kAXSecureTextFieldSubrole: kind = "password"
        case kAXSearchFieldSubrole: kind = "search"
        case "AXTabButton": kind = "tab"
        case kAXCloseButtonSubrole, kAXMinimizeButtonSubrole, kAXZoomButtonSubrole, "AXFullScreenButton": kind = "window button"
        default: break
        }
        let order = kind == "field" || kind == "textarea" || kind == "search" ? [2, 3, 8, 9] : [2, 3, 9]
        var label = order.lazy.compactMap { (v[$0] as? String)?.trimmed }.first { !$0.isEmpty } ?? ""
        // Never read what is written inside a text field.
        if label.isEmpty, !["field", "textarea", "search", "password"].contains(kind) {
            var left = 8
            label = text(inside: v[7] as? [AXUIElement] ?? [], left: &left, files: files)
        }
        let checked = kind == "checkbox" || kind == "radio" ? (copy(node, kAXValueAttribute) as? NSNumber).map { $0 != 0 } : nil
        return Target(role: kind, label: Safety.brief(label), checked: checked, rect: box)
    }

    /// `files`: in Finder the name of a file stands in a text field.
    private func text(inside nodes: [AXUIElement], left: inout Int, files: Bool = false) -> String {
        for node in nodes where left > 0 {
            left -= 1
            let v = read(node, [kAXRoleAttribute, kAXTitleAttribute, kAXDescriptionAttribute, kAXChildrenAttribute])
            let own = v[0] as? String == kAXStaticTextRole || (files && v[0] as? String == kAXTextFieldRole) ? copy(node, kAXValueAttribute) as? String : nil
            for s in [own, v[1] as? String, v[2] as? String] { if let s = s?.trimmed, !s.isEmpty { return s } }
            let deeper = text(inside: v[3] as? [AXUIElement] ?? [], left: &left, files: files)
            if !deeper.isEmpty { return deeper }
        }
        return ""
    }

    private func read(_ node: AXUIElement, _ keys: [String]) -> [AnyObject?] {
        var out: CFArray?
        guard AXUIElementCopyMultipleAttributeValues(node, keys as CFArray, [], &out) == .success,
              let values = out as? [AnyObject], values.count == keys.count else { return Array(repeating: nil, count: keys.count) }
        return values
    }
    private func copy(_ node: AXUIElement, _ key: String) -> AnyObject? {
        var out: CFTypeRef?
        return AXUIElementCopyAttributeValue(node, key as CFString, &out) == .success ? out : nil
    }
    private func element(_ node: AXUIElement, _ key: String) -> AXUIElement? {
        guard let v = copy(node, key), CFGetTypeID(v) == AXUIElementGetTypeID() else { return nil }
        return (v as! AXUIElement)
    }
    private func children(_ node: AXUIElement) -> [AXUIElement] { copy(node, kAXChildrenAttribute) as? [AXUIElement] ?? [] }
    private func rect(_ v: [AnyObject?], _ i: Int) -> CGRect? {
        guard let a = v[i], let b = v[i + 1], CFGetTypeID(a) == AXValueGetTypeID(), CFGetTypeID(b) == AXValueGetTypeID() else { return nil }
        var p = CGPoint.zero, s = CGSize.zero
        guard AXValueGetValue(a as! AXValue, .cgPoint, &p), AXValueGetValue(b as! AXValue, .cgSize, &s) else { return nil }
        return CGRect(origin: p, size: s)
    }
}

extension Duration {
    var ms: Double { Double(components.seconds) * 1000 + Double(components.attoseconds) / 1e15 }
}
