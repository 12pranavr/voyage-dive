import Foundation

/// A pattern that is made only once. Making a long one anew for every name in a window takes longer than looking.
struct Pattern: Sendable {
    private let made: NSRegularExpression?, broken: Bool
    /// `broken` is the answer when the pattern itself cannot be read. A rule that asks or refuses goes on asking then, and one that lets something through has to say `false`.
    init(_ pattern: String, broken: Bool = true) { made = try? NSRegularExpression(pattern: pattern); self.broken = broken }
    func finds(_ text: String) -> Bool { made.map { $0.firstMatch(in: text, range: NSRange(location: 0, length: text.utf16.count)) != nil } ?? broken }
}

/// ChatGPT and its family. An AI answers there, so writing and sending ask nothing. But that AI can work this Mac by itself:
/// a message with something risky in it is shown before it goes, and what it asks leave for is answered by the owner's own click.
extension Safety {
    public static func answers(_ bundle: String) -> Bool { hit(#"(?i)^com\.openai\."#, bundle) }

    /// The end of a button that also names its key: "Allow once ⌘⏎", "Approve (y)".
    private static let hint = #"(?:\W+(?:[a-z0-9]|enter|return|esc|escape|tab))?\W*$"#
    private static let start = #"(?i)^\W*(?:\d{1,2}\W+)?"#
    /// "Allow", "Always allow", "Approve", "Take control", "Run once", "Yes, and don't ask again".
    private static let leave = Pattern(start + #"(?:(?:yes\W+)?(?:(?:always|auto|just|only)[\W_]+)?(?:allow|approve|accept|grant|trust|authori[sz]e|permit|hand over|take (?:over|control)|let (?:chatgpt|codex|it)|(?:give|share) .{0,30}(?:access|control|permission))\b(?!\W+lists?\b)|yes\W+\w|(?:yes\W+)?(?:always\W+)?(?:run|execute)(?:\W+(?:once|anyway|always|commands?|it|this|all|now|code|scripts?|outside|without|in|for|with)\b.{0,40})?"# + hint + ")")
    /// The same in other languages, by how the word begins.
    private static let abroad = Pattern(#"(?i)^\W*(?:\d{1,2}\W+)?(?:(?:immer|toujours|siempre|sempre|altijd|zawsze|vzdy|vždy|ja|oui|si|sí|tak|ano|áno)\W+)?(?:erlaub|zulass|gestatt|genehmig|akzeptier|zustimm|autoriser|autorizar|autorizza|permett|permitir|permite|consenti|approuv|approva|aprobar|aprueb|aprovar|accept(?:er|ez|eren)\b|aceptar|acepto|accett|aceitar|toesta|goedkeur|zezw|zatwierd|akceptuj|povol|schval|prijmout|dovol|ausfuhren|executer|executar|ejecutar|esegui|uruchom|spust|разреш|одобр|прин|अनुमति|स्वीकार|मंज|許可|承認|常に許可|允许|允許|始终允许|批准|接受|허용|항상|승인)"#)
    /// Refusals. They need no question, but they stand next to one.
    private static let refusals = Pattern(#"(?i)^\W*(?:\d{1,2}\W+)?(?:(?:nein|non|no|nie|ne)\W+)?(?:ablehn|verweiger|nicht erlaub|refuser|refusez|denegar|rechaz|rifiut|nega\b|weiger|odmow|odrzu|zamit|odmit|запрет|отклон|अस्वीकार|拒否|拒绝|拒絕|거부)"#)
    /// Words that only agree to what the box around them says.
    private static let nods = Pattern(start + #"(?:ok(?:ay)?|yes|sure|continue|proceed|confirm|go ahead)"# + hint), steps = Pattern(start + #"(?:start|enable|turn on|next|done|submit|apply|got it|understood|i understand)"# + hint)
    private static let asksLeave = #"(?i)\b(?:allow|access|permissions?|permit|control|approv(?:e|al)|trust|authori[sz]e|commands?|terminal|sandbox|wants? to|would like to|needs? (?:to|your)|is (?:trying|asking|about) to|on your (?:mac|behalf|computer)|run|execute)\b"#
    /// The buttons and choices of a question about leave: "Allow", "Deny", "1. Yes", "No, and tell it what to do instead".
    private static let choices = Pattern(start + #"(?:always (?:allow|approve)\b.{0,60}|(?:yes\W+)?(?:(?:always|never|don['’]?t|do not)\W+)?(?:allow|approve|deny|reject|decline)(?:\W+(?:once|always|all|for|this|and|it|in|on|to|access|anyway|commands?|plan|chatgpt|codex)\b.{0,60})?"# + hint + #"|(?:yes|no), (?:and|allow|proceed|run|approve|always|deny|keep|tell|continue)\b)|^\W*\d{1,2}\W+(?:yes|no)\b"#)
    /// Languages that put the word at the end: "Einmal erlauben", "一度だけ許可".
    private static let ends = Pattern(#"(?i)\b(?:erlauben|zulassen|genehmigen|ablehnen|verweigern|toestaan|weigeren|goedkeuren)\W*$|許可|承認|拒否|允许|允許|批准|拒绝|拒絕|허용|승인|거부|अनुमति|अस्वीकार"#)
    private static func foreign(_ pattern: Pattern, _ label: String) -> Bool { label.split(separator: " ").count < 6 && (pattern.finds(label) || pattern.finds(Words.fold(label)) || (label.count < 40 && ends.finds(label))) }

    /// A button that gives such an AI leave to do something. "Continue" and "OK" count when the box around them asks for that, or when nobody can tell what it says.
    public static func permits(_ target: Target, said: String = "") -> Bool {
        let t = read(target), name = t.label.components(separatedBy: " > ").last ?? t.label, words = name.split(separator: " ").count
        // The title of an old chat can begin like that as well: "Allow the camera in Safari".
        guard !t.isField, words > 0, words <= (["row", "link"].contains(t.role) ? 2 : ["text", "icon"].contains(t.role) ? 3 : 14) else { return false }
        return leave.finds(name) || foreign(abroad, name) || (nods.finds(name) && (said.isEmpty || hit(asksLeave, said))) || (steps.finds(name) && hit(asksLeave, said))
    }
    /// Something that stands only in a question about leave. While it can be seen, Return, other keys and a button such as Submit could be the answer.
    public static func permission(_ target: Target) -> Bool {
        guard ["button", "menu", "popup", "radio", "checkbox"].contains(target.role), target.label.split(separator: " ").count < 16 else { return false }
        let t = read(target)
        return choices.finds(t.label) || foreign(abroad, t.label) || foreign(refusals, t.label)
    }
    /// A button that takes whatever is chosen above it.
    public static func steps(_ target: Target) -> Bool { steps.finds(read(target).label) }
    /// What changes code or hands it to others, in the part of that app for programmers.
    static func ships(_ target: Target) -> Bool {
        let t = read(target)
        return !["row", "link", "text"].contains(t.role) && t.label.split(separator: " ").count < 5 && hit(#"(?i)^\W*(?:commit|push|apply|merge|deploy|(?:create|open) (?:an? )?(?:draft )?(?:pr|pull request))\b"#, t.label)
    }
    /// A button that hands the waiting words over. One without a name can be the arrow that does it.
    public static func dispatches(_ target: Target) -> Bool {
        let t = read(target), name = t.label.components(separatedBy: " > ").last ?? t.label
        guard !t.isField else { return false }
        return Router.key(name).isEmpty || sends(t) || hit(#"(?i)^\W*submit\b|\bsend\b|\barrow\b|"# + start + #"(?:ask|start|go|queue|steer|enter|return|research|create|generate|build|plan)(?:\W+(?:chatgpt|codex|tasks?|research|agent|building|now|it|this|messages?|prompts?))?"# + hint, name)
    }
    /// A field for commands inside such an app is a terminal like any other.
    public static func commands(_ field: Target) -> Bool { field.isField && hit(#"(?i)\b(?:terminal|shell|console|command line)\b"#, field.label) }

    /// Words that count wherever they stand in a message.
    private static let touchy = Pattern(#"(?i)\b(?:sudo|pass ?(?:word|code|phrase|key)s?|keychain|otp|(?:api|secret|private|recovery) keys?|(?:give|grant|get|gain|allow|request)\b.{0,30}\baccess|(?:give|grant|allow)\b.{0,30}\bpermissions?|pay(?:s|ing)?(?!\W+attention)|delet(?:e|es|ing|ion)|eras(?:e|es|ing)|wip(?:e|es|ing) (?!(?:transitions?|cuts?|left|right|from|to|across)\b)|(?<!style )transfer(?:s|ring)?|(?:un)?install(?:s|ing|er)?|buy(?:s|ing)?|purchas(?:e|es|ing)|shut(?:ting)? ?down|reboot|restart(?:ing)?|factory reset|empty (?:the |my )?(?:bin|trash)|format (?:the|my|this) (?:disk|drive|card|mac)|command line|(?:in|open|use|via|with) (?:the |my |your )?terminal|(?:run(?:s|ning)?|execut(?:e|es|ing))\W+(?:(?:the|this|that|these|my|an?|your|some|all|it)\W+)?(?:\w+\W+)?(?:commands?|scripts?|code|programs?|installers?|terminal|npm|npx|pip\d*|brew|git|python\d*|node|bash|zsh|sh|shell|curl|docker))\b"#)
    /// Deleting, paying, installing and passwords in Hindi and Kannada. The verb stands at the end there, so nobody can tell an order from a mention, and each needs a click.
    private static let local = Pattern(#"डिलीट|मिटा|खरीद|ख़रीद|भुगतान|पेमेंट|इंस्टॉल|पासवर्ड|पैसे (?:भेज|ट्रांसफर)|ಡಿಲೀಟ್|ಅಳಿಸ|ಖರೀದಿ|ಪಾವತಿ|ಪೇಮೆಂಟ್|ಇನ್ಸ್ಟಾಲ್|ಪಾಸ್ವರ್ಡ್|ಹಣ (?:ಕಳುಹಿಸ|ಕಳಿಸ|ವರ್ಗಾ)"#)
    /// Where a deed is told to be done, not only talked about: "Send it to Rohan", "write it and post it", "I want you to book a flight". "A mail I can send" and "How do I sell this?" are none.
    private static let told = #"(?i)(?:^\W*|[.!?;:,\n–—-]\s*|\b(?:and|then|please|now|also|just|go|immediately|directly|(?:sure|remember|forget) to|(?:can|could|will|would|must|should|may) (?:you|it)|(?:you|it|chatgpt|codex|agent) (?:to|can|must|should|may|will))\s+)"#
    /// Money, access, new programs, running code, and what is gone for good.
    private static let deed = Pattern(told + #"(?:(?:pay(?!\W+attention)|buy|purchase|subscribe|unsubscribe|transfer|withdraw|donate|deposit|delete|erase|wipe|(?:un)?install|overwrite|authori[sz]e|deploy|shut ?down|restart|reboot|execute|submit|confirm|agree)\b|(?:order|book|reserve|trade|sell|bid|bet|reset|grant|allow|approve|accept|trust|renew|cancel|discard|merge)\W+(?:an?|the|my|our|it|this|that|these|those|them|all|every|any|some|one|two|\d+)\b|(?:remove|eliminate) (?:everything (?:on|in|from) my|(?:(?:all|every|my|the|this|these|those|our|of) )*(?:(?!(?:from|in|of|on|at|with|to)\b)\w+ ){0,2}(?:files?|folders?|apps?|accounts?|users?|members?|documents?|photos?|e?mails?|messages?|chats?|backups?))\b|empty (?:the |my )?(?:bin|trash)|give\b.{0,30}\baccess|sign (?:in|out|up)\b|log (?:in|out|on)\b|run\b(?!\W+(?:time|through|length|order|of show|down|along|across|away|towards?|into|after|from|like)\b))"#)
    /// An answer for the owner: "click Allow", "press yes".
    private static let nod = Pattern(#"(?i)\b(?:click|press|tap|hit|choose|select|answer|say)\b.{0,20}\b(?:allow|approve|accept|yes|ok(?:ay)?|confirm|agree|pay|buy|send|delete|install|run)\b"#)
    /// What reaches other people.
    private static let reaches = Pattern(told + #"(?:(?:send|post|publish|submit|forward|upload|tweet|retweet|invite)\W+(?:it|this|that|them|these|those|him|her|an?|the|my|our|to|on|everyone|all|now)\b|share\b.{1,40}\b(?:with|to|on)\b|(?:send|e-?mail|message|whatsapp|dm|ping|text|call)\W+(?:(?-i:[A-Z])|him\b|her\b|them\b|my\b|the\b|everyone\b|all\b))"#)
    private static let secret = Pattern(#"(?i)\b(?:give|tell|type|enter|send|show|share|read|find|copy|use|change|reset|get|export|open|look up|paste|upload)\b.{0,40}\b(?:pass ?(?:word|code|phrase|key)s?|keychain|otp|(?:api|secret|private|recovery) keys?)\b"#)
    /// The deeds in other languages, at the start of a sentence or after an "and". Some of these words are plain English as well: "a confirmation letter", "eliminate the noise", "the commander", and Dona Paula is a beach.
    private static let toldAbroad = #"(?:^\W*|[.!?;:,\n–—-]\s*|\b(?:and|then|please|und|dann|bitte|y|et|puis|e|poi|i|a|en|dan)\s+)"# + riskyAbroad
    private static func overseas(_ pattern: String, _ text: String) -> Bool { hitFolded(pattern, text.replacingOccurrences(of: #"(?i)\b(?:confirm\w*|eliminat\w*|commander|dona)\b"#, with: " ", options: .regularExpression)) }
    private static func sentences(_ text: String) -> [String] { text.components(separatedBy: CharacterSet(charactersIn: ".!?;\n\r\u{2028}\u{2029}")).map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty } }

    /// Words to an AI that could make it do what asks everywhere else on this Mac.
    public static func heavy(_ text: String) -> Bool {
        let text = read(Target(role: "text", label: text)).label
        return touchy.finds(text) || reaches.finds(text) || overseas(riskyAbroad, text) || orders(text)
    }
    /// The ones among them that need a real click: money, access, secrets, running code, and what is gone for good.
    public static func orders(_ text: String) -> Bool {
        let text = read(Target(role: "text", label: text)).label
        return deed.finds(text) || nod.finds(text) || local.finds(text) || secret.finds(text) || hit(shell, text) || final(text) || overseas(toldAbroad, text)
    }
    /// Words for a question, so that a yes is never blind. Of very long ones the beginning, what is risky in them and the end, and then `whole` is false.
    public static func quoted(_ text: String, _ most: Int = 600) -> (words: String, whole: Bool) {
        let one = shown(text.components(separatedBy: .newlines).map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }.joined(separator: " / "))
        guard one.count > most else { return (one, true) }
        let rest = sentences(String(one.dropFirst(most / 2))).filter(heavy).prefix(3).map { $0.count > 90 ? String($0.prefix(90)) + "…" : $0 }
        return (([String(one.prefix(most / 2))] + rest + [String(one.suffix(most / 6))]).joined(separator: " … ") + " (\(one.count) characters)", false)
    }
}
