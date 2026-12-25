import Foundation

/// A spoken yes or no to the question under the notch. It counts only when somebody starts to speak after the question came, says nothing else with it,
/// and means that very question. It reads what Jarvis's ears tell: when a voice starts and stops, and the words with their place in the sound.
public struct SpokenAnswer: Sendable {
    /// Then a bare "yes" is not enough, it has to say what: "yes, send it". So it is when the owner also talks with somebody else, or lets the question wait.
    public private(set) var strict: Bool
    private let asked: Double, words: Set<String>, deeds: Set<String>
    private var old: Double, began = Double.infinity, quiet = 0.0, changed = 0.0, speaking = false, played = false, parts: [String] = [], tail = ""
    static let pause = 0.45, soon = 20.0

    /// `old` is the place in the sound up to which the words were acted on already. They belong to the wish, not to the answer. `question` comes without the text that would be sent.
    public init(asked: Double, question: String, old: Double = -1, strict: Bool = false) {
        self.asked = asked; self.old = old; self.strict = strict
        let w = Set(Router.key(question).split(separator: " ").map(String.init))
        words = w; deeds = Set(Self.kinds.filter { !w.isDisjoint(with: $0) }.joined())
    }

    /// One line from the ears. `now` runs on the same clock as theirs. True is yes, false is no, nil is nothing yet.
    public mutating func hear(_ e: [String: Any], now: Double) -> Bool? {
        if now > asked + Self.soon { strict = true }
        switch e["ev"] as? String {
        case "ears": played = e["on"] as? Bool == true && e["rate"] == nil; old = -1; forget()     // they started anew, and the sound counts from zero. A recording in place of the microphone is nobody's answer
        case "spoken": played = true; forget()
        case "voice":
            let t = e["t"] as? Double ?? now
            speaking = e["on"] as? Bool ?? false
            if !speaking { quiet = t } else if t - quiet > Self.pause { forget(); began = t > asked + 0.3 ? t : .infinity }     // something new, not the rest of the same sentence
        case "words":
            let text = e["text"] as? String ?? "", from = e["from"] as? Double ?? 0, to = e["to"] as? Double ?? 0, end = e["final"] as? Bool ?? false
            // What was still on its way when the question came belongs to the wish before it.
            guard now > asked + 0.8, now > began + 0.2 else { old = max(old, to); return nil }
            guard !played, from >= old - 0.05 else { return nil }
            if text != tail { changed = now }
            tail = text
            if end { parts.append(text); tail = ""; old = max(old, to) }
        default: break
        }
        return settled(now: now)
    }
    private mutating func forget() { parts = []; tail = "" }

    /// Nobody speaks any more and the words stand still.
    private mutating func settled(now: Double) -> Bool? {
        guard began < now, !speaking, now - changed > 0.1 else { return nil }
        let all = (parts + [tail]).joined(separator: " ")
        guard all.contains(where: \.isLetter) else { return nil }
        let (answer, whole) = Self.meaning(all, words: words, deeds: deeds, strict: strict)
        // "Yes, send it" is complete. After a bare "yes" something may follow.
        guard now - quiet >= (whole || answer == false ? 0.35 : 0.6) else { return nil }
        if answer == nil, Self.plain(all).split(separator: " ").count > 2 { strict = true }
        forget()
        return answer
    }

    /// Verbs that mean the same to somebody who answers.
    private static let kinds: [[String]] = [["send", "post", "publish", "share", "submit", "reply", "forward", "tweet", "comment", "schedule"], ["delete", "remove", "trash", "bin", "throw"], ["move", "drag", "drop", "put"], ["leave", "unsubscribe"], ["click", "press", "tap"]]
    /// What to say when a bare "yes" is not enough.
    public static func full(_ question: String) -> String {
        let w = Router.key(question).split(separator: " ").map(String.init)
        let verb = kinds.lazy.compactMap { k in w.first { k.contains($0) } }.first ?? "do"
        return "yes, \(["trash": "delete", "bin": "delete", "throw": "delete"][verb] ?? verb)" + (["leave", "unsubscribe"].contains(verb) ? "" : " it")
    }

    private static func plain(_ text: String) -> String {
        Words.fold(text).replacingOccurrences(of: "['’]", with: "", options: .regularExpression).replacingOccurrences(of: #"[^\p{L}\p{N}]+"#, with: " ", options: .regularExpression).trimmingCharacters(in: .whitespaces)
    }
    private static let soft = "(?:okay|ok|so|and|um|uh|hmm|oh|ah|well|please|hey|jarvis|alright|all right|fine|great|good|perfect|now)"
    private static let yes = "(?:yes|yeah|yea|yep|yup|ya|yah|haan|han|sure|of course)"
    private static let no = "(?:no|nope|nah|dont|do not|cancel|stop|never ?mind|leave it|not now|not yet|nahi|nahin)"
    private static let any = "(?:do (?:it|that|this)|go ahead|go for it|proceed|continue|confirm(?:ed)?(?: (?:it|that|this))?)"
    private static let what = "(?: (?:it|this|that|them|these|those|all|one|the|now|away|off|on|photo|picture|image|message|mail|email|text|file|video|post|reply|comment|return|button|group))*"

    /// Yes, no or neither, and whether that is all somebody would say. "Okay" is what people say all the time, so alone it is neither. A no may go on: "no, the other one".
    static func meaning(_ text: String, words: Set<String>, deeds: Set<String>, strict: Bool) -> (yes: Bool?, whole: Bool) {
        let k = plain(text), named = k.split(separator: " ").contains("jarvis")
        func parts(_ p: String) -> [String]? {
            guard let r = try? NSRegularExpression(pattern: "^" + p + "$"), let m = r.firstMatch(in: k, range: NSRange(k.startIndex..., in: k)) else { return nil }
            return (0..<m.numberOfRanges).map { Range(m.range(at: $0), in: k).map { String(k[$0]) } ?? "" }
        }
        if let m = parts("(?:\(soft) )*\(no)\\b(.*)") {
            if strict, !named, m[1].split(separator: " ").count > 3 { return (nil, false) }
            return (false, true)
        }
        let deed = deeds.isEmpty ? "(?!)" : "(?:\(deeds.sorted().joined(separator: "|")))\(what)(?: to((?: [a-z0-9]+){1,3}))?"
        let lead = "(?:(?:you can|you may|please|just|now|go ahead and) )*", end = "(?: (?:please|now|jarvis|man|bro|yaar|sir|okay|ok|yes|yeah))*"
        guard let m = parts("(?:\(soft) )*(?:\(yes)(?: (?:\(yes)|\(soft)))*(?: \(lead)(?:(\(deed))|(\(any))))?|\(lead)(?:(\(deed))|(\(any))))\(end)") else { return (nil, false) }
        // "Yes, send it to Vikram" is no yes to a question that names somebody else.
        let names = (m[2] + m[5]).split(separator: " ").map(String.init), exact = !(m[1] + m[4]).isEmpty
        guard names.allSatisfy({ words.contains($0) || ["him", "her", "them"].contains($0) }) else { return (nil, false) }
        return strict && !exact && !named ? (nil, false) : (true, exact || !(m[3] + m[6]).isEmpty)
    }
}
