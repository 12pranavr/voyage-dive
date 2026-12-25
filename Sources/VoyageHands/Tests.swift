import AppKit
import HandsCore
import SwiftUI

/// Pictures of the sign, for checking how it looks. Needs no permission and controls nothing.
@MainActor func render(to folder: String) {
    func save(_ name: String, _ view: some View) {
        let r = ImageRenderer(content: view); r.scale = 2
        if let t = r.nsImage?.tiffRepresentation, let png = NSBitmapImageRep(data: t)?.representation(using: .png, properties: [:]) { try? png.write(to: URL(fileURLWithPath: folder + "/" + name + ".png")) }
    }
    let n = CGSize(width: 190, height: 33), back = LinearGradient(colors: [Color(red: 0.36, green: 0.5, blue: 0.72), Color(red: 0.85, green: 0.72, blue: 0.62)], startPoint: .top, endPoint: .bottom)
    func sign(_ s: Saying) -> some View { Island(say: s, icon: nil, notch: n, still: true).frame(width: 560, height: s.question ? 160 : 96).background(back) }
    save("signs", VStack(spacing: 10) {
        sign(Saying(emoji: "👀", title: "Jarvis is looking at your screen"))
        sign(Saying(emoji: "🖐️", title: "Jarvis is controlling Notes", detail: "Typing", hint: "Esc stops"))
        sign(Saying(emoji: "🎮", title: "Jarvis is playing in Chess", hint: "Esc stops"))
        sign(Saying(emoji: "💬", title: "Pick one, or say its number"))
        sign(Saying(emoji: "👂", title: "Send it to Rohan 101? “hi, are we still on for 7?”", hint: "Say “yes” or “no”", question: true))
        sign(Saying(emoji: "👂", title: "Post it on linkedin.com?", hint: "Say “yes, post it”, or “no”", question: true))
        sign(Saying(emoji: "✋", title: "Click “Pay now” on shop.example?", hint: "This one needs your click", question: true))
    })
    save("glow", Glow(on: true).frame(width: 756, height: 491).background(back))
    save("setup", Setup(hands: true, eyes: false, allowed: false).background(Color(nsColor: .windowBackgroundColor)))
}

/// Reads and checks a window of its own, so the reading code is known to work before the owner turns on any switch.
@MainActor enum SelfTest {
    static func run() {
        let app = NSApplication.shared; app.setActivationPolicy(.accessory)
        let w = NSWindow(contentRect: CGRect(x: 60, y: 90, width: 460, height: 330), styleMask: [.titled, .closable], backing: .buffered, defer: false)
        w.title = "Self test"; w.contentView = NSHostingView(rootView: Sample()); w.orderFrontRegardless()
        let bar = NSMenu(), file = NSMenuItem(), menu = NSMenu(title: "File")
        menu.addItem(NSMenuItem(title: "Export…", action: #selector(NSApplication.arrangeInFront(_:)), keyEquivalent: "e")); let off = NSMenuItem(title: "Greyed out", action: nil, keyEquivalent: ""); menu.addItem(off)
        bar.addItem(NSMenuItem()); file.title = "File"; file.submenu = menu; bar.addItem(file); app.mainMenu = bar
        Task {
            try? await sleepMS(900)
            let s = Screen(), me = getpid(), f = Front(pid: me, name: "Self test", bundle: "in.voyage.advance")
            print("trusted", AXIsProcessTrusted(), "eyes", Eyes.open)
            guard let shot = await s.scan(f, texts: true) else { print("NO SHOT"); exit(1) }
            print("scan", shot.items.count, "things in", Int(shot.ms), "ms, complete", shot.complete)
            for (i, t) in shot.targets.enumerated() { print(" ", i + 1, t.role, Prompt.quote(t.label), t.rect.integral, t.checked.map { $0 ? "on" : "off" } ?? "") }
            print("rects", await s.rects(shot.items).filter { $0 != nil }.count, "of", shot.items.count)
            var same = 0; for it in shot.items { if let a = await s.again(it, files: false), a.role == it.target.role, a.label == it.target.label { same += 1 } }
            print("again", same, "of", shot.items.count)
            for path in [["File", "Export"], ["File", "Greyed out"], ["File", "Nothing"]] {
                switch await s.menu(me, path) { case .found: print("menu", path, "found"); case .off(let n): print("menu", path, "off", n); case .missing(let n, let all): print("menu", path, "missing", n, "of", all) }
            }
            print("words", await s.words(f, typed: true))
            if let b = shot.targets.first(where: { $0.label == "Press me" }) { print("under", await s.at(CGPoint(x: b.rect.midX, y: b.rect.midY)).map { "\($0.role) \($0.label)" } ?? "nothing") }
            let a = Self.dot(.red), b = Self.dot(.red), c = Self.dot(.blue)
            print("pictures apart: same", Eyes.apart(a, b), "different", Int(Eyes.apart(a, c)))
            exit(0)
        }
        app.run()
    }
    static func dot(_ c: NSColor) -> CGImage {
        let x = CGContext(data: nil, width: 40, height: 40, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
        x.setFillColor(c.cgColor); x.fill(CGRect(x: 0, y: 0, width: 40, height: 40)); return x.makeImage()!
    }
    struct Sample: View {
        @State private var name = "Typed words"
        @State private var on = true
        @State private var secret = "hidden"
        var body: some View {
            VStack(alignment: .leading) {
                Text("A plain sentence on the screen").accessibilityAddTraits(.isStaticText)
                Image(systemName: "photo").accessibilityLabel("Holiday picture")
                Button("Press me") {}
                Toggle("Keep a copy", isOn: $on)
                TextField("Name", text: $name)
                SecureField("Password", text: $secret)
                List { Text("Row one"); Text("Row two") }.frame(height: 90)
            }.padding()
        }
    }
}
