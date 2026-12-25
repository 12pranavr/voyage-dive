import CoreGraphics
import Foundation

public struct Target: Equatable, Sendable {
    public let role, label: String
    public let checked: Bool?
    public let rect: CGRect
    public init(role: String, label: String, checked: Bool? = nil, rect: CGRect = .zero) {
        self.role = role; self.label = label; self.checked = checked; self.rect = rect
    }
    public var isField: Bool { ["field", "textarea", "search"].contains(role) }
}

public enum Step: Equatable, Sendable {
    case click(Int)
    case type(Int?, String)
    case key([String])
    case scroll(Int)          // lines, positive is down
    case glide(down: Bool, toEnd: Bool)  // to the end of the page, or slowly until stopped
    case notifications        // opens Notification Center
    case back(Int)            // to the app and window of an earlier request
    case take(Int)            // the words change a request that is still running
    case open(String)
    case web(String, String)  // site, search words (may be empty)
    case look                 // the screen changed, plan again
    case read                 // plan again with the text on screen
    case see(whole: Bool)     // plan again with a picture of the window, or of the whole screen
    case windows              // plan again with the list of open windows
    case window(Int)          // brings an open window to the front
    case point(Int, Int, String)  // clicks a place in the picture
    case note(String)         // a fact or plan to keep for the rest of the request
    case hard                 // hand over to the stronger model
    case say(String)
    case done

    /// A model sometimes writes the whole plan on one line, as in the step list of the prompt: click 11 "All Clear" | click 22 "1" | done.
    /// That line becomes its steps, but only when every piece is a step. Any other line stays as it is.
    public static func pieces(_ raw: String) -> [String] {
        guard parse(raw) == nil, raw.contains(" | ") else { return [raw] }
        let bits = raw.components(separatedBy: " | ").map { $0.trimmingCharacters(in: .whitespaces) }
        return bits.count > 1 && bits.allSatisfy({ parse($0) != nil }) ? bits : [raw]
    }

    /// The same stream with one-line plans split into their steps.
    public static func pieces(_ lines: AsyncThrowingStream<String, Error>) -> AsyncThrowingStream<String, Error> {
        AsyncThrowingStream { go in
            let task = Task {
                do {
                    for try await line in lines { for piece in pieces(line) { go.yield(piece) } }
                    go.finish()
                } catch { go.finish(throwing: error) }
            }
            go.onTermination = { _ in task.cancel() }
        }
    }

    /// One line of model output. Anything unrecognised is nil and never runs.
    public static func parse(_ raw: String) -> Step? {
        let line = raw.trimmingCharacters(in: .whitespaces)
        let parts = line.split(separator: " ", maxSplits: 1).map(String.init)
        guard let verb = parts.first?.lowercased() else { return nil }
        let rest = parts.count > 1 ? parts[1].trimmingCharacters(in: .whitespaces) : ""
        switch verb {
        case "click":
            let bits = rest.split(separator: " ", maxSplits: 1).map(String.init)
            guard let n = bits.first.flatMap({ Int($0) }), bits.count == 1 || unquote(bits[1]) != nil else { return nil }
            // 0 is a control the next screen will show. It needs a name to be found by.
            if n == 0, bits.count == 1 { return nil }
            return .click(n)
        case "type":
            if rest.hasPrefix("\""), let text = unquote(rest) { return .type(nil, text) }
            let bits = rest.split(separator: " ", maxSplits: 1).map(String.init)
            // type N "field name" "text": the name form also comes with a number from the list.
            if bits.count == 2, let n = Int(bits[0]), let both = pair(bits[1]) { return .type(n, both.1) }
            if bits.count == 2, bits[0] == "0" { return nil }
            guard bits.count == 2, let n = Int(bits[0]), let text = unquote(bits[1]) else { return nil }
            return .type(n, text)
        case "key": return Keys.parse(rest).map(Step.key)
        case "scroll":
            let bits = rest.lowercased().split(separator: " ")
            guard let way = bits.first, way == "up" || way == "down" else { return nil }
            if bits.count == 2, bits[1] == "end" || bits[1] == "slowly" { return .glide(down: way == "down", toEnd: bits[1] == "end") }
            let n = min(60, max(1, bits.count > 1 ? Int(bits[1]) ?? 9 : 9))
            return .scroll(way == "down" ? n : -n)
        case "open": return unquoteLoose(rest).map(Step.open)
        case "web":
            let bits = rest.split(separator: " ", maxSplits: 1).map(String.init)
            guard let site = bits.first.flatMap(Sites.name) else { return nil }
            if bits.count == 1 { return .web(site, "") }
            guard let words = bits[1] == "\"\"" ? "" : unquote(bits[1]), Sites.url(site, words) != nil else { return nil }
            return .web(site, words)
        case "say": return unquoteLoose(rest).map(Step.say)
        case "notifications" where rest.isEmpty: return .notifications
        case "back": return Int(rest.drop { $0 == "#" }).map(Step.back)
        case "take": return Int(rest.drop { $0 == "#" }).map(Step.take)
        case "note": return unquoteLoose(rest).map(Step.note)
        case "look" where rest.isEmpty: return .look
        case "read" where rest.isEmpty: return .read
        case "see" where rest.isEmpty || rest.lowercased() == "screen": return .see(whole: !rest.isEmpty)
        case "windows" where rest.isEmpty: return .windows
        case "window": return Int(rest).map(Step.window)
        case "point":
            let bits = rest.split(separator: " ", maxSplits: 2).map(String.init)
            guard bits.count == 3, let x = Int(bits[0]), let y = Int(bits[1]), let name = unquote(bits[2])?.trimmingCharacters(in: .whitespaces), !name.isEmpty else { return nil }
            return .point(x, y, name)
        case "hard" where rest.isEmpty: return .hard
        case "done" where rest.isEmpty: return .done
        default: return nil
        }
    }

    /// The model names each control it clicks. A wrong number then shows up as a wrong name.
    /// `among` is the whole list. A name that is exactly another control's name means that control, even with a role word in front.
    public static func names(_ raw: String, _ target: Target, among targets: [Target] = []) -> Bool {
        if target.label.isEmpty { return true }
        let bits = raw.trimmingCharacters(in: .whitespaces).split(separator: " ", maxSplits: 2).map(String.init)
        guard bits.count == 3, let said = unquote(bits[2])?.trimmingCharacters(in: .whitespaces), !said.isEmpty else { return false }
        return fits(said, target, among: targets)
    }

    /// A said name fits a control when it is the start of its label. The list shows the role first, so "row Anna Lee" fits too.
    /// `among` is the whole list: a name that is exactly another control's name means that control.
    static func fits(_ said: String, _ target: Target, among targets: [Target] = []) -> Bool {
        let a = Router.key(said), b = Router.key(target.label), role = Router.key(target.role)
        if a.isEmpty || b.isEmpty { return said == target.label }
        func starts(_ a: String) -> Bool { a == b || b.hasPrefix(a + " ") || (a.count >= 12 && b.hasPrefix(a)) }
        if starts(a) { return true }
        // An exact name of another control means that control, even with a role word in front.
        if targets.contains(where: { $0 != target && Router.key($0.label) == a }) { return false }
        return !role.isEmpty && a.hasPrefix(role + " ") && starts(String(a.dropFirst(role.count + 1)))
    }

    /// The name in click 0 "Send" or type 0 "To" "text": a control the plan expects on the next screen.
    public static func later(_ raw: String) -> String? {
        let bits = raw.trimmingCharacters(in: .whitespaces).split(separator: " ", maxSplits: 2).map(String.init)
        guard bits.count == 3, bits[1] == "0" else { return nil }
        let name: String?
        switch bits[0].lowercased() {
        case "click": name = unquote(bits[2])
        case "type": name = pair(bits[2])?.0
        default: return nil
        }
        return name.map { $0.trimmingCharacters(in: .whitespaces) }.flatMap { $0.isEmpty ? nil : $0 }
    }

    /// The control a name means on a new screen. Only one clear match counts: an exact name first, then the start of a label.
    /// Text goes only into fields. Anything else, or two matches, is nil and the AI looks again.
    /// `rows` says which row each control sits in, see `opener`.
    public static func find(_ name: String, in targets: [Target], typing: Bool, rows: [Int?] = []) -> Int? {
        let all = matches(name, in: targets, typing: typing, rows: rows)
        return all.count == 1 ? all[0] : nil
    }

    /// The name fits more than one control, such as an artist in the sidebar and in the results. Waiting will not settle that: only the AI can choose.
    public static func several(_ name: String, in targets: [Target], typing: Bool, rows: [Int?] = []) -> Bool { matches(name, in: targets, typing: typing, rows: rows).count > 1 }

    /// Whether to end the search for a name that has no single match. `still`: two reads in a row were the same. `changed`: this is a new screen.
    /// `waited`: 450 ms went by. A new, still screen that shows the name more than once ends it at once.
    public static func stopLooking(several: Bool, still: Bool, changed: Bool, waited: Bool) -> Bool { still && (waited || (several && changed)) }

    /// A click on a list row often only selects it. When the row holds a link of its own name, or one single button that starts with it and says more,
    /// that control is what opens the thing. A row with no name of its own is called after its first button, such as Star, so the same name on a button does not count.
    /// `rows[i]` is the index of the row that control `i` sits in, nil when it is in none.
    /// Nil when `i` is not a row, when nothing in it has its name, or when a click there would need a question.
    public static func opener(_ i: Int, in targets: [Target], rows: [Int?]) -> Int? {
        guard targets.indices.contains(i), targets[i].role == "row", rows.count == targets.count else { return nil }
        let name = Router.key(targets[i].label), inside = targets.indices.filter { rows[$0] == i }
        guard !name.isEmpty else { return nil }
        func fit(_ j: Int, exact: Bool = true) -> Bool {
            let label = Router.key(targets[j].label)
            return ((exact && label == name) || label.hasPrefix(name + " ")) && Safety.check(.click(j + 1), target: targets[j], focus: nil, bundle: "none") == .allow
        }
        let links = inside.filter { targets[$0].role == "link" && fit($0) }, buttons = inside.filter { targets[$0].role == "button" }
        return links.first { Router.key(targets[$0].label) == name } ?? links.first ?? (buttons.count == 1 && fit(buttons[0], exact: false) ? buttons[0] : nil)
    }

    /// The owner wants something to open, so a last click that changed nothing has not done the job. "Select" and "click" ask for no more than the click.
    public static func opens(_ request: String) -> Bool {
        request.range(of: #"(?i)\b(open|show|go to|go back to|take me|bring up|pull up|switch to|play|start|launch|view)\b"#, options: .regularExpression) != nil
    }

    /// The owner wants the row itself, for a copy, a move or a delete.
    public static func selects(_ request: String) -> Bool { request.range(of: #"(?i)\b(select|highlight)\b"#, options: .regularExpression) != nil }

    /// Whether the screen answered a click on a row. A row that only became selected leaves the list as it was, apart from a button or two
    /// that show up under the pointer. `before` and `now` are the controls of the same window.
    public static func reacted(_ row: Target, before: [Target], now: [Target]) -> Bool {
        func names(_ all: [Target]) -> Set<String> { Set(all.map { "\($0.role) \($0.label) \($0.checked.map { $0 ? "on" : "off" } ?? "")" }) }
        let old = names(before), new = names(now)
        return !now.contains { $0.role == row.role && $0.label == row.label } || old.symmetricDifference(new).count > 2
    }

    private static func matches(_ name: String, in targets: [Target], typing: Bool, rows: [Int?]) -> [Int] {
        let pool = targets.indices.filter { typing ? targets[$0].isField : targets[$0].role != "window button" }
        let wanted = Router.key(name)
        guard !wanted.isEmpty else { return [] }
        let exact = pool.filter { i in
            let label = Router.key(targets[i].label), role = Router.key(targets[i].role)
            return !label.isEmpty && (label == wanted || role + " " + label == wanted)
        }
        let all = exact.isEmpty ? pool.filter { !targets[$0].label.isEmpty && fits(name, targets[$0]) } : exact
        // A row and the control in it that opens it are one thing, not two.
        return typing ? all : Set(all.map { opener($0, in: targets, rows: rows) ?? $0 }).sorted()
    }

    /// Whether a name match on a re-scan is the new control, not one the old screen had.
    /// `old`: the screen before the step had one of that name. `changed`: the screen or the front app is different now.
    /// A screen that never changes, such as a keypad, counts after 250 ms, but only for a harmless click: never typing, and never sending, paying or deleting.
    public static func fresh(old: Bool, changed: Bool, typing: Bool, waited: Bool, harmless: Bool) -> Bool {
        !old || changed || (!typing && waited && harmless)
    }

    /// A re-scan may land in another app only when the last step meant to open it.
    public static func sameApp(was: Int32, now: Int32, expected: Bool) -> Bool { was == now || expected }

    /// A web step of the same request already put these words in the search field. Typing them again adds them to it ("RadioheadRadiohead").
    /// Message bodies and pages (textarea) and password fields are never meant. `field` is where the text would go.
    public static func retypes(_ step: Step, into field: Target?, searched: [String]) -> Bool {
        guard case .type(_, let text) = step, let field, field.role == "field" || field.role == "search" else { return false }
        let words = Router.key(text)
        return !words.isEmpty && searched.contains { Router.key($0) == words }
    }

    /// Two quoted strings, such as "To" "anna@example.com".
    static func pair(_ s: String) -> (String, String)? {
        var quoted: [String] = [], part = "", inside = false, escaped = false
        for c in s {
            if inside {
                part.append(c)
                if escaped { escaped = false } else if c == "\\" { escaped = true } else if c == "\"" { inside = false; quoted.append(part); part = "" }
            } else if c == "\"" { inside = true; part = "\"" } else if c != " " { return nil }
        }
        guard !inside, quoted.count == 2, let a = unquote(quoted[0]), let b = unquote(quoted[1]) else { return nil }
        return (a, b)
    }

    static func unquote(_ s: String) -> String? {
        guard s.count >= 2, s.hasPrefix("\""), s.hasSuffix("\"") else { return nil }
        return (try? JSONDecoder().decode(String.self, from: Data(s.utf8))) ?? String(s.dropFirst().dropLast())
    }
    static func unquoteLoose(_ s: String) -> String? {
        let v = unquote(s) ?? s
        return v.isEmpty ? nil : v
    }
}

public enum Keys {
    public static let codes: [String: UInt16] = [
        "a": 0, "s": 1, "d": 2, "f": 3, "h": 4, "g": 5, "z": 6, "x": 7, "c": 8, "v": 9, "b": 11, "q": 12, "w": 13,
        "e": 14, "r": 15, "y": 16, "t": 17, "1": 18, "2": 19, "3": 20, "4": 21, "6": 22, "5": 23, "=": 24, "9": 25,
        "7": 26, "-": 27, "8": 28, "0": 29, "]": 30, "o": 31, "u": 32, "[": 33, "i": 34, "p": 35, "return": 36,
        "l": 37, "j": 38, "'": 39, "k": 40, ";": 41, ",": 43, "/": 44, "n": 45, "m": 46, ".": 47, "tab": 48,
        "space": 49, "delete": 51, "escape": 53, "forwarddelete": 117, "home": 115, "end": 119, "pageup": 116,
        "pagedown": 121, "left": 123, "right": 124, "down": 125, "up": 126,
    ]
    public static let modifiers = ["cmd", "ctrl", "option", "shift"]
    /// Control with M, J or C is the Return key under another name, from the days of the typewriter.
    public static func same(_ keys: [String]) -> [String] { keys.count == 2 && keys[0] == "ctrl" && ["m", "j", "c"].contains(keys[1]) ? ["return"] : keys }
    /// The keys of a menu command the way a step writes them. macOS counts Shift 1, Option 2, Control 4, 8 means without Command, and 16 is the fn key, which no step can press.
    /// Arrows, delete and the like have no sign of their own there, only the number of the key.
    public static func name(_ sign: String, code: Int?, modifiers m: Int) -> String? {
        guard m & 16 == 0 else { return nil }
        let plain = sign.count == 1 && sign.unicodeScalars.allSatisfy { $0.value > 32 && $0.value < 127 }
        guard let key = plain ? sign.lowercased() : code.flatMap({ c in codes.first { Int($0.value) == c && $0.key.count > 1 }?.key }) else { return nil }
        return ((m & 8 == 0 ? ["cmd"] : []) + (m & 4 != 0 ? ["ctrl"] : []) + (m & 2 != 0 ? ["option"] : []) + (m & 1 != 0 ? ["shift"] : []) + [key]).joined(separator: " ")
    }
    /// The same keys, always written the way `name` does.
    public static func written(_ keys: [String]) -> String { (modifiers.filter(keys.contains) + keys.filter { !modifiers.contains($0) }).joined(separator: " ") }
    private static let alias = ["command": "cmd", "control": "ctrl", "alt": "option", "enter": "return", "esc": "escape",
                                "backspace": "delete", "spacebar": "space", "plus": "=", "minus": "-", "equal": "=", "equals": "="]
    /// A sign on its own means the sign, as on a calculator: "key +" is shift and =, never the = key.
    private static let signs: [String: [String]] = ["+": ["shift", "="], "plus": ["shift", "="], "*": ["shift", "8"], "asterisk": ["shift", "8"]]

    public static func parse(_ raw: String) -> [String]? {
        if let sign = signs[raw.lowercased().trimmingCharacters(in: .whitespaces)] { return sign }
        var text = raw.lowercased()
        for (a, b) in [("page up", "pageup"), ("page down", "pagedown"), ("+", " ")] {
            text = text.replacingOccurrences(of: a, with: b)
        }
        let keys = text.split(separator: " ").map { alias[String($0)] ?? String($0) }
        guard (1...5).contains(keys.count), let last = keys.last, codes[last] != nil,
              keys.dropLast().allSatisfy(modifiers.contains), Set(keys).count == keys.count else { return nil }
        return keys
    }
}

public enum Prompt {
    /// Screen text on one line inside quotes it cannot close.
    public static func quote(_ s: String, _ max: Int = 60) -> String { "\"" + clean(s, max).replacingOccurrences(of: "\"", with: "'") + "\"" }
    static func clean(_ s: String, _ max: Int = 70) -> String { String(s.components(separatedBy: .newlines).joined(separator: " ").prefix(max)) }
}
