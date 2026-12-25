import CoreGraphics
import Foundation

/// Open windows with their places, front to back. This needs no picture and no extra permission.
public struct Place: Equatable, Sendable {
    public let app: String, rect: CGRect, pid: Int32, id: Int, title: String
    public init(app: String, rect: CGRect, pid: Int32, id: Int = 0, title: String = "") { self.app = app; self.rect = rect; self.pid = pid; self.id = id; self.title = title }

    /// What may be told about a window that is not in front. Nothing about a private one.
    public static func told(_ title: String) -> String { title.range(of: #"(?i)\b(incognito|inprivate|private brows\w*|private window|private)\b"#, options: .regularExpression) == nil ? String(title.prefix(120)) : "" }

    /// The window that shows at a point. `all` is front to back.
    public static func top(_ point: CGPoint, _ all: [Place]) -> Place? { all.first { $0.rect.contains(point) } }

    /// Words about where things are. The window list costs about 15 tokens per window, so other requests go without it.
    public static func asked(_ words: String) -> Bool {
        words.range(of: #"(?i)\b(windows?|above|below|beneath|underneath|behind|beside|next to|on top|(top|bottom|left|right|upper|lower|other)[ -]?(hand )?(side|corner|half|one|app|window|screen)|on the (left|right)|to the (left|right)|(which|what) apps?|(apps?|everything|all) (that are |that is )?(open|running|visible)|open apps|on (my|the) screen|monitor|desktop)\b"#, options: .regularExpression) != nil
    }

    /// Words that point at one window. General words such as "windows" or "desktop" do not.
    static func pointed(_ words: String) -> Bool {
        words.range(of: #"(?i)\b((window|app) ?(is|that is|that's)? ?(above|below|beneath|underneath|under|behind|beside|next to|on top|(on|to|at|in) the (far )?(left|right|top|bottom|upper|lower))|(top|bottom|left|right|upper|lower|other)[ -]?(hand |most )?(app|window))\b"#, options: .regularExpression) != nil
    }

    public static func lines(_ all: [Place], screens: [CGRect]) -> String {
        func n(_ v: CGFloat) -> String { String(Int(v.rounded())) }
        let rows = all.enumerated().map { i, p in "\(i + 1) \(Prompt.quote(p.app, 40)) left \(n(p.rect.minX)) top \(n(p.rect.minY)) width \(n(p.rect.width)) height \(n(p.rect.height))" }
        let size = screens.map { "left \(n($0.minX)) top \(n($0.minY)) width \(n($0.width)) height \(n($0.height))" }.joined(separator: " and ")
        return "\nOpen windows, front to back (a smaller top is higher up; screen: \(size)):\n" + (rows.isEmpty ? "(none)" : rows.joined(separator: "\n"))
    }
}
