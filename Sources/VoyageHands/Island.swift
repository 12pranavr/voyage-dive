import AppKit
import SwiftUI

enum Look { static let coral = Color(red: 0.90, green: 0.47, blue: 0.33) }

/// The black shape that grows out of the notch.
struct Notch: Shape {
    var round: CGFloat = 20, ear: CGFloat = 9
    func path(in b: CGRect) -> Path {
        var p = Path()
        p.move(to: CGPoint(x: b.minX, y: b.minY))
        p.addQuadCurve(to: CGPoint(x: b.minX + ear, y: b.minY + ear), control: CGPoint(x: b.minX + ear, y: b.minY))
        p.addLine(to: CGPoint(x: b.minX + ear, y: b.maxY - round))
        p.addQuadCurve(to: CGPoint(x: b.minX + ear + round, y: b.maxY), control: CGPoint(x: b.minX + ear, y: b.maxY))
        p.addLine(to: CGPoint(x: b.maxX - ear - round, y: b.maxY))
        p.addQuadCurve(to: CGPoint(x: b.maxX - ear, y: b.maxY - round), control: CGPoint(x: b.maxX - ear, y: b.maxY))
        p.addLine(to: CGPoint(x: b.maxX - ear, y: b.minY + ear))
        p.addQuadCurve(to: CGPoint(x: b.maxX, y: b.minY), control: CGPoint(x: b.maxX - ear, y: b.minY))
        p.closeSubpath()
        return p
    }
}

/// The same on a Mac with a notch: it hangs from the notch, its right edge is that of the notch, and it only grows to the left. In the menu bar itself it is no wider than the notch, so no menu and no sign of another program lies under it. Its owner's right side is full of those.
struct Flag: Shape {
    var neck: CGFloat, top: CGFloat, round: CGFloat = 20, ear: CGFloat = 9
    func path(in b: CGRect) -> Path {
        let n = b.maxX - neck, wide = max(0, n - b.minX), e = min(ear, wide / 2), c = min(14, wide / 2)
        var p = Path()
        p.move(to: CGPoint(x: b.maxX, y: b.minY))
        p.addLine(to: CGPoint(x: b.maxX, y: b.maxY - round))
        p.addQuadCurve(to: CGPoint(x: b.maxX - round, y: b.maxY), control: CGPoint(x: b.maxX, y: b.maxY))
        p.addLine(to: CGPoint(x: b.minX + round, y: b.maxY))
        p.addQuadCurve(to: CGPoint(x: b.minX, y: b.maxY - round), control: CGPoint(x: b.minX, y: b.maxY))
        p.addLine(to: CGPoint(x: b.minX, y: b.minY + top + c))
        p.addQuadCurve(to: CGPoint(x: b.minX + c, y: b.minY + top), control: CGPoint(x: b.minX, y: b.minY + top))
        p.addLine(to: CGPoint(x: n - e, y: b.minY + top))
        p.addQuadCurve(to: CGPoint(x: n, y: b.minY + top - e), control: CGPoint(x: n, y: b.minY + top))
        p.addLine(to: CGPoint(x: n, y: b.minY))
        p.closeSubpath()
        return p
    }
}

/// What the sign says right now.
struct Saying: Equatable {
    var emoji = "", title = "", detail = "", hint = "", question = false
    @MainActor static func of(_ h: Hands) -> Saying? {
        if let q = h.question {
            let how = switch h.way { case .click: "This one needs your click"; case .voice(let say): say.map { "Say “\($0)”, or “no”" } ?? "Say “yes” or “no”" }
            return Saying(emoji: h.way == .click ? "✋" : "👂", title: q, hint: how, question: true)
        }
        switch h.sign {
        case .looking(let app): return Saying(emoji: "👀", title: "Jarvis is looking at \(app)")
        case .acting(let app): return Saying(emoji: "🖐️", title: "Jarvis is controlling \(app)", detail: h.detail, hint: "Esc stops")
        case .playing(let app): return Saying(emoji: "🎮", title: "Jarvis is playing in \(app)", hint: "Esc stops")
        case .reacting(let app): return Saying(emoji: "⚡️", title: "Jarvis is clicking by itself in \(app)", hint: "Esc stops")
        case .stopped(let why): return Saying(emoji: "⏹️", title: "Stopped", detail: why)
        case .here: return Saying(emoji: "💬", title: h.note.isEmpty ? "Jarvis is here" : h.note)
        case .none: return h.note.isEmpty ? nil : Saying(emoji: "💬", title: h.note)
        }
    }
}

struct Island: View {
    let say: Saying?, icon: NSImage?, notch: CGSize, still: Bool
    var place: (CGRect) -> Void = { _ in }, answer: (Bool) -> Void = { _ in }
    /// Free room right of the notch in the window of the sign, for its shadow.
    static let room: CGFloat = 30
    private var hangs: Bool { notch.width > 0 }

    var body: some View {
        VStack(alignment: hangs ? .trailing : .center, spacing: 0) {
            if let say {
                VStack(spacing: 0) {
                    Color.clear.frame(width: hangs ? notch.width : 34, height: max(notch.height, 6))
                    Group { if say.question { ask(say) } else { line(say) } }.frame(minWidth: notch.width)
                }
                .background { Group { if hangs { Flag(neck: notch.width, top: notch.height).fill(.black) } else { Notch().fill(.black) } }.shadow(color: .black.opacity(0.4), radius: 12, y: 5) }
                .background(GeometryReader { g in Color.clear.onChange(of: g.frame(in: .global), initial: true) { _, r in place(CGRect(x: r.minX, y: r.minY + notch.height, width: r.width, height: r.height - notch.height)) } })     // the menu bar beside the notch stays usable
                .padding(.trailing, hangs ? Self.room : 0)
                .transition(.move(edge: .top).combined(with: .opacity))
            }
            Spacer(minLength: 0)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: hangs ? .topTrailing : .top)
        .animation(.spring(duration: 0.34, bounce: 0.24), value: say)
        .environment(\.colorScheme, .dark)
    }

    private func line(_ say: Saying) -> some View {
        HStack(spacing: 9) {
            emoji(say.emoji, 21)
            VStack(alignment: .leading, spacing: 0) {
                Text(say.title).font(.system(size: 13, weight: .semibold)).foregroundStyle(.white)
                if !say.detail.isEmpty { Text(say.detail).font(.system(size: 11)).foregroundStyle(.white.opacity(0.62)) }
            }.lineLimit(1)
            if !say.hint.isEmpty { Text(say.hint).font(.system(size: 10.5, weight: .medium)).foregroundStyle(.white.opacity(0.75)).padding(.horizontal, 7).padding(.vertical, 3).background(.white.opacity(0.14), in: Capsule()) }
        }
        .fixedSize().padding(.horizontal, hangs ? 17 : 26).padding(.top, 5).padding(.bottom, 10)
    }

    private func ask(_ say: Saying) -> some View {
        let long = say.title.count > 180     // what is sent to an AI is shown whole
        return VStack(spacing: 11) {
            HStack(alignment: .top, spacing: 10) {
                emoji(say.emoji, 23)
                Text(say.title).font(.system(size: long ? 12.5 : 14, weight: .semibold)).foregroundStyle(.white).fixedSize(horizontal: false, vertical: true).frame(maxWidth: long ? 520 : 380, alignment: .leading)
            }
            Text(say.hint).font(.system(size: 12, weight: .medium)).foregroundStyle(.white.opacity(0.72)).lineLimit(1)
            HStack(spacing: 9) {
                button("No", .white.opacity(0.16)) { answer(false) }
                button("Yes", Look.coral) { answer(true) }
            }
        }
        .padding(.horizontal, hangs ? 19 : 28).padding(.top, 8).padding(.bottom, 16)
    }
    private func button(_ words: String, _ fill: Color, _ go: @escaping () -> Void) -> some View {
        Button(action: go) { Text(words).font(.system(size: 13, weight: .semibold)).foregroundStyle(.white).frame(width: 96, height: 30).background(fill, in: Capsule()).contentShape(Capsule()) }.buttonStyle(.plain)
    }
    @ViewBuilder private func emoji(_ e: String, _ size: CGFloat) -> some View {
        if still { Text(e).font(.system(size: size)) } else {
            Text(e).font(.system(size: size)).id(e)
                .phaseAnimator([0.0, 1, 0, -1]) { v, p in v.rotationEffect(.degrees(p * (e == "👀" ? 5 : 10))).offset(x: e == "👀" ? p * 2 : 0) } animation: { _ in .easeInOut(duration: 0.28) }
                .transition(.scale(scale: 0.4).combined(with: .opacity))
        }
    }
}

/// A soft light along the edges of the screen, only while Jarvis has its hands on something.
struct Glow: View {
    let on: Bool
    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(LinearGradient(colors: [Look.coral, .orange, Look.coral, .pink], startPoint: .topLeading, endPoint: .bottomTrailing), lineWidth: 12).blur(radius: 13)
            RoundedRectangle(cornerRadius: 12, style: .continuous).strokeBorder(Look.coral.opacity(0.85), lineWidth: 2)
        }
        .opacity(on ? 1 : 0).animation(.easeInOut(duration: 0.3), value: on).allowsHitTesting(false)
    }
}

/// The one-time set-up: two Mac switches and one yes.
struct Setup: View {
    let hands: Bool, eyes: Bool, allowed: Bool
    var asked = false, open: (String) -> Void = { _ in }, allow: () -> Void = {}, again: () -> Void = {}
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(spacing: 10) {
                Image(nsImage: NSWorkspace.shared.icon(forFile: Bundle.main.bundlePath)).resizable().frame(width: 46, height: 46)
                VStack(alignment: .leading, spacing: 1) {
                    Text(hands && eyes && allowed ? "All set" : "Switch on Voyage Advance").font(.system(size: 18, weight: .bold))
                    Text(hands && eyes && allowed ? "Jarvis can now see and press on this Mac." : "Two switches and your OK. Look for this orange icon.").font(.system(size: 12.5)).foregroundStyle(.secondary)
                }
            }.padding(.bottom, 16)
            row(1, "Hands", "In the list that opens, switch on Voyage Advance.", hands, "Open switch") { open("Privacy_Accessibility") }
            Divider().padding(.leading, 40)
            row(2, "Eyes", asked ? "Switched it on? Then press Restart, so macOS lets it see." : "The same once more, in the next list.", eyes, asked ? "Restart" : "Open switch") { if asked { again() } else { open("Privacy_ScreenCapture") } }
            Divider().padding(.leading, 40)
            row(3, "Your OK", "One yes for the whole Mac. It still asks before it sends, deletes or pays.", allowed, "Allow") { allow() }
            Text("Password apps stay closed to Jarvis. An emoji under the notch always shows when it looks or controls. Escape stops it.").font(.system(size: 11.5)).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true).padding(.top, 14)
        }
        .padding(22).frame(width: 440)
    }
    private func row(_ n: Int, _ name: String, _ words: String, _ done: Bool, _ button: String, _ go: @escaping () -> Void) -> some View {
        HStack(spacing: 12) {
            ZStack {
                Circle().fill(done ? Color.green : Look.coral.opacity(0.18)).frame(width: 27, height: 27)
                if done { Image(systemName: "checkmark").font(.system(size: 12, weight: .bold)).foregroundStyle(.white) } else { Text("\(n)").font(.system(size: 13, weight: .bold)).foregroundStyle(Look.coral) }
            }
            VStack(alignment: .leading, spacing: 1) { Text(name).font(.system(size: 14, weight: .semibold)); Text(words).font(.system(size: 12)).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true) }
            Spacer(minLength: 8)
            if !done { Button(button, action: go).buttonStyle(.borderedProminent).tint(Look.coral).controlSize(.regular) }
        }.padding(.vertical, 11)
    }
}
