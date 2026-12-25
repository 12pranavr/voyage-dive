import AppKit
@testable import HandsCore
import WebKit
// The reflex against a real page in a window far outside the screen: checks/reflex.sh [seconds]. No permission is needed, nothing is shown, and the Mac's own mouse stays where it is.
// The pictures come from WebKit instead of the screen, and the hand's events go only into that window. Everything between them is the code of the app.

private let page = #"""
<!doctype html><meta charset=utf-8><style>
body{margin:0;background:#10131a;color:#eef1f7;font:15px -apple-system;user-select:none;overflow:hidden}
.grid{position:absolute;left:40px;top:40px;display:grid;grid-template-columns:repeat(16,28px);gap:3px}.grid div{width:28px;height:28px;background:#1f2533;border-radius:4px}.grid div.on{background:#3d7bff}
.ball{position:absolute;width:44px;height:44px;border-radius:50%;background:#3d7bff}
.more{position:absolute;left:640px;top:60px;width:600px}.bar{display:inline-block;width:28px;margin-right:9px;background:#3d7bff;vertical-align:bottom}
.go{display:inline-block;background:#3d7bff;border-radius:12px;padding:12px 26px;margin:22px 0}.ink{color:#3d7bff}.frame{width:28px;height:28px;border:3px solid #3d7bff;box-sizing:border-box}
</style><body><script>
let seed=7;const rnd=n=>{seed=seed*16807%2147483647;return seed%n},S={n:0,miss:0,ms:0,moves:0},cells=[];
function start(mode){
 document.body.innerHTML='';cells.length=0;Object.assign(S,{n:0,miss:0,ms:0,moves:0,at:'',mode});const now=()=>performance.now();
 if(mode!=='balls'){
  const g=document.createElement('div');g.className='grid';document.body.append(g);for(let i=0;i<256;i++){const c=document.createElement('div');cells.push(c);g.append(c)}
  // busy: a chart, a button with a word, blue writing and an empty frame beside it, and every fifth square comes twice in a row. One bar of the chart is just as big as a square. two: always two squares at once.
  if(mode==='busy')document.body.insertAdjacentHTML('beforeend','<div class=more><div>'+[28,60,96,140,110].map(h=>`<i class=bar style="height:${h}px"></i>`).join('')+'</div><div class=go>Send</div><p class=ink>All the words here are blue, and there are a lot of them.</p><div class=frame></div></div>');
  const on=new Map(),put=not=>{let i;do i=rnd(256);while(on.has(i)||i===not);on.set(i,now());cells[i].className='on'};put(-1);if(mode==='two')put(-1);
  g.onmousedown=e=>{const i=cells.indexOf(e.target);if(i<0)return;if(!on.has(i)){S.miss++;S.at=`cell ${i}, hit ${S.n}, now ${[...on.keys()]}`;return}S.n++;S.ms+=now()-on.get(i);if(mode==='busy'&&S.n%5===0){on.set(i,now());return}on.delete(i);cells[i].className='';put(i)};
  document.body.onmousedown=e=>{if(!cells.includes(e.target)&&e.target!==g){S.miss++;S.at=`${e.clientX} ${e.clientY}, hit ${S.n}, now ${[...on.keys()]}`}}
 }else{
  let b,x,y,vx,t,born;const fresh=()=>{b&&b.remove();b=document.createElement('div');b.className='ball';x=60+rnd(700);y=60+rnd(700);vx=(rnd(2)?1:-1)*(120+rnd(180));t=born=now();document.body.append(b);
   b.onmousedown=e=>{e.stopPropagation();S.n++;S.ms+=now()-born;fresh()}};
  fresh();document.body.onmousedown=()=>S.miss++;clearInterval(window.tick);window.tick=setInterval(()=>{const n=now();x+=vx*(n-t)/1000;t=n;if(x<20||x>1400){vx=-vx;x=Math.max(20,Math.min(1400,x))}b.style.transform=`translate(${x}px,${y}px)`},4)
 }}
addEventListener('mousemove',()=>S.moves++);
</script>
"""#

private let size = CGSize(width: 1512, height: 982), area = CGRect(origin: .zero, size: CGSize(width: 1512, height: 982))
private var up: Double { ProcessInfo.processInfo.systemUptime }
private func middle(_ v: [Double]) -> Double { v.isEmpty ? 0 : v.sorted()[v.count / 2] }
private func show(_ v: Double, _ n: Int = 1) -> String { String(format: "%.\(n)f", v) }
/// Seconds of a processor core this program has used so far.
private var used: Double { var u = rusage(); getrusage(RUSAGE_SELF, &u); return Double(u.ru_utime.tv_sec + u.ru_stime.tv_sec) + Double(u.ru_utime.tv_usec + u.ru_stime.tv_usec) / 1e6 }
/// The check of the app before each press, for a thing macOS has no name for.
private func rules(_ own: Target? = nil) async -> String? { await Reflex.refuses(Safety.names("the blue square", own: own, browser: true, around: []), bundle: "com.google.Chrome", drafting: false, place: .other) }

/// The page as the ground of the reflex.
final class Room: NSObject, Ground, WKNavigationDelegate, @unchecked Sendable {
    let web: WKWebView, win: NSWindow
    private let pictures = Newest<(found: [CGRect], at: Double)>()
    private var hand = CGPoint(x: 700, y: 900), loaded: CheckedContinuation<Void, Never>?, filming = false, asked = 0.0, count = 0, judged: Task<String?, Never>?
    var shots: [Double] = [], finds: [Double] = [], way: [Int] = [], steps = 0
    /// How long the look before a press takes here, and how late a picture comes. The real ones need the permission, so these are only stand-ins for their time.
    var look = 0.012, late = 0.0
    @MainActor override init() {
        let c = WKWebViewConfiguration(); c.preferences.inactiveSchedulingPolicy = .none
        web = WKWebView(frame: CGRect(origin: .zero, size: size), configuration: c)
        win = NSWindow(contentRect: CGRect(x: -9000, y: -9000, width: size.width, height: size.height), styleMask: [.borderless], backing: .buffered, defer: false)
        super.init()
        // WebKit rests pages nobody can see. This one has to go on.
        let off = Selector(("_setWindowOcclusionDetectionEnabled:"))
        if web.responds(to: off) { typealias F = @convention(c) (AnyObject, Selector, Bool) -> Void; unsafeBitCast(web.method(for: off), to: F.self)(web, off, false) }
        web.navigationDelegate = self; win.contentView = web; win.orderBack(nil)
    }
    func webView(_: WKWebView, didFinish _: WKNavigation!) { loaded?.resume(); loaded = nil }
    @MainActor func load(_ file: URL? = nil) async {
        // What a page would send to its server stays in it.
        web.configuration.userContentController.addUserScript(WKUserScript(source: "window.sent=[];window.fetch=(u,o)=>{o&&o.body&&sent.push(...o.body.trim().split('\\n').map(l=>JSON.parse(l)));return Promise.resolve({})}", injectionTime: .atDocumentStart, forMainFrameOnly: true))
        await withCheckedContinuation { loaded = $0; if let file { web.loadFileURL(file, allowingReadAccessTo: file.deletingLastPathComponent()) } else { web.loadHTMLString(page, baseURL: nil) } }
    }
    @MainActor func js(_ s: String) async -> [String: Double] { (try? await web.evaluateJavaScript(s + ";S")) as? [String: Any] == nil ? [:] : ((try? await web.evaluateJavaScript("S")) as? [String: Any] ?? [:]).compactMapValues { $0 as? Double } }

    @MainActor func picture() async -> CGImage? { try? await web.takeSnapshot(configuration: nil).cgImage(forProposedRect: nil, context: nil, hints: nil) }
    @MainActor func film(_ l: Spots.Look, scale: Double) {
        filming = true
        Task { @MainActor in
            while filming {
                let at = up
                guard let i = await picture() else { continue }
                let took = up - at, (found, find) = await Task.detached { () -> ([CGRect], Double) in Self.dots(i, scale) { let t = up; let f = Spots.find(l, in: $0, area: area); return (f, up - t) } }.value
                shots.append(took * 1000); finds.append(find * 1000)
                if late > 0 { DispatchQueue.global(qos: .userInteractive).asyncAfter(deadline: .now() + late) { [pictures] in pictures.put((found, at)) } } else { pictures.put((found, at)) }
            }
        }
    }
    @MainActor func cut() { filming = false }
    /// The picture as the stream would give it: smaller than the page, in the same colours.
    static func dots<T>(_ i: CGImage, _ scale: Double, _ use: (Dots) -> T) -> T {
        let w = Int(size.width * scale), h = Int(size.height * scale), c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
        c.interpolationQuality = .low; c.draw(i, in: CGRect(x: 0, y: 0, width: w, height: h))
        return use(Dots(c.data!, width: w, height: h, row: c.bytesPerRow))
    }

    var now: Double { up }
    var pointer: CGPoint { hand }
    var over: String? { nil }
    func picture(_ wait: Double) async -> (found: [CGRect], at: Double)? { await pictures.take(wait) }
    func check(_: CGPoint) { asked = up; judged = Task { await rules() } }
    func verdict() async -> String? { let why = await judged?.value, left = asked + look - up; if left > 0 { try? await Task.sleep(nanoseconds: UInt64(left * 1e9)) }; return why }
    func told(_: Reflex) {}
    func move(_ p: CGPoint) { hand = p; steps += 1; Task { @MainActor in self.event(.mouseMoved, p) } }
    func press(_ p: CGPoint) async -> Bool {
        hand = p; way.append(steps); steps = 0
        await MainActor.run { event(.leftMouseDown, p) }
        try? await Task.sleep(nanoseconds: 16_000_000)
        await MainActor.run { event(.leftMouseUp, p) }
        return true
    }
    /// An event for this window only. It never goes through the Mac's own event stream.
    @MainActor private func event(_ t: NSEvent.EventType, _ p: CGPoint) {
        count += 1
        guard let e = NSEvent.mouseEvent(with: t, location: CGPoint(x: p.x, y: size.height - p.y), modifierFlags: [], timestamp: up, windowNumber: win.windowNumber, context: nil, eventNumber: count, clickCount: t == .mouseMoved ? 0 : 1, pressure: t == .leftMouseDown ? 1 : 0) else { return }
        switch t { case .leftMouseDown: web.mouseDown(with: e); case .leftMouseUp: web.mouseUp(with: e); default: web.mouseMoved(with: e) }
    }
}

/// A made-up screen in memory with as many pictures a second as the stream gives at most, to see what our own part costs: the finder, the engine, the rules and the steps of the hand. macOS's part is not in it.
final class Feed: Ground, @unchecked Sendable {
    private let w = 756, h = 491, dots: UnsafeMutablePointer<UInt32>, pictures = Newest<(found: [CGRect], at: Double)>(), queue = DispatchQueue(label: "feed", qos: .userInteractive), timer: DispatchSourceTimer
    private var hand = CGPoint(x: 700, y: 900), asked = 0.0, cell = 0, look: Task<String?, Never>?, l: Spots.Look!
    var frames = 0, hits = 0
    init() {
        dots = .allocate(capacity: w * h); dots.initialize(repeating: 0xFF10_131A, count: w * h); timer = DispatchSource.makeTimerSource(flags: .strict, queue: queue)
        for k in 0..<256 { paint(k, 0xFF1F_2533) }; paint(cell, 0xFF3D_7BFF)
        l = Spots.learn(all, at: middle, area: area)?.look
        timer.schedule(deadline: .now(), repeating: 1 / 120.0, leeway: .nanoseconds(0)); timer.setEventHandler { [self] in frames += 1; pictures.put((Spots.find(l, in: all, area: area), up)) }
    }
    private var all: Dots { Dots(dots, width: w, height: h, row: w * 4) }
    var middle: CGPoint { CGPoint(x: Double(20 + cell % 16 * 15 + 7) * 2, y: Double(20 + cell / 16 * 15 + 7) * 2) }
    private func paint(_ k: Int, _ c: UInt32) { for y in 0..<14 { for x in 0..<14 { dots[(20 + k / 16 * 15 + y) * w + 20 + k % 16 * 15 + x] = c } } }
    func go() { timer.resume() }
    func stop() { queue.sync { timer.cancel() } }
    var now: Double { up }
    var pointer: CGPoint { hand }
    var over: String? { nil }
    func picture(_ wait: Double) async -> (found: [CGRect], at: Double)? { await pictures.take(wait) }
    func check(_: CGPoint) { asked = up; look = Task { await rules() } }
    func verdict() async -> String? { let why = await look?.value, left = asked + 0.012 - up; if left > 0 { try? await Task.sleep(nanoseconds: UInt64(left * 1e9)) }; return why }
    func move(_ p: CGPoint) { hand = p }
    func press(_ p: CGPoint) async -> Bool {
        queue.asyncAfter(deadline: .now() + 0.016) { [self] in if hypot(p.x - middle.x, p.y - middle.y) < 14 { hits += 1 }; paint(cell, 0xFF1F_2533); cell = (cell * 97 + 31) % 256; paint(cell, 0xFF3D_7BFF) }
        try? await Task.sleep(nanoseconds: 16_000_000); return true
    }
    func told(_: Reflex) {}
}

@main enum Proof {
    @MainActor static var bad = 0
    @MainActor static func check(_ what: String, _ ok: Bool) { print((ok ? "ok   " : "BAD  ") + what); if !ok { bad += 1 } }

    @MainActor static func run(_ long: Double) async {
        let room = Room(); await room.load()
        // 1. The finder on the pictures of real pages, in both sizes.
        for mode in ["grid", "busy", "two", "balls"] {
            _ = await room.js("start('\(mode)')"); try? await Task.sleep(nanoseconds: 250_000_000)
            guard let i = await room.picture(), let spot = (try? await room.web.evaluateJavaScript("(()=>{const b=document.querySelector('.on,.ball').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()")) as? [Double] else { check("\(mode): no picture", false); continue }
            for scale in [0.5, 1.0] {
                Room.dots(i, scale) { p in
                    guard let l = Spots.learn(p, at: CGPoint(x: spot[0], y: spot[1]), area: area) else { return check("\(mode) \(p.width)x\(p.height): it cannot be learned", false) }
                    var times: [Double] = [], found: [CGRect] = []
                    for _ in 0..<400 { let t = up; found = Spots.find(l.look, in: p, area: area); times.append((up - t) * 1000) }
                    // A ball goes on while its place is asked for, so there only the number counts.
                    let right = found.count == (["two", "busy"].contains(mode) ? 2 : 1) && (mode == "balls" || found.contains { $0.contains(CGPoint(x: spot[0], y: spot[1])) })
                    check("finder \(mode.padding(toLength: 5, withPad: " ", startingAt: 0)) \(p.width)x\(p.height): \(found.count) found, \(show(middle(times), 3)) ms in the middle, \(show(times.sorted()[395], 3)) ms at worst", right && middle(times) < 1)
                }
            }
        }
        // Pictures that are hard on it: every dot another colour, and all of them the wanted one.
        for (name, v) in [("noise", nil as UInt8?), ("one colour", 200)] {
            var dots = [UInt8](repeating: v ?? 0, count: 1512 * 982 * 4), g = SystemRandomNumberGenerator()
            if v == nil { for k in dots.indices { dots[k] = g.next() } }
            dots.withUnsafeBytes { b in
                let p = Dots(b.baseAddress!, width: 1512, height: 982, row: 1512 * 4), l = Spots.Look(low: SIMD4(100, 100, 100, 0), high: SIMD4(220, 220, 220, 255), size: CGSize(width: 28, height: 28), fill: 1)
                var times: [Double] = []; for _ in 0..<60 { let t = up; _ = Spots.find(l, in: p, area: area); times.append((up - t) * 1000) }
                print("     finder on \(name) 1512x982: \(show(middle(times), 3)) ms in the middle")
            }
        }
        // 2. The rules before a press. How long macOS takes to tell what is at a place can only be measured with the permission.
        for (name, label) in [("the same name", { _ in "cell" }), ("a new name each time", { "cell \($0)" })] as [(String, (Int) -> String)] {
            var times: [Double] = []
            for k in 0..<100 { let t = up; _ = await rules(Target(role: "text", label: label(k))); times.append((up - t) * 1000) }
            print("     the rules before a press, \(name): \(show(middle(times), 3)) ms in the middle, \(show(times.max()!, 1)) ms at worst")
        }
        // The load: our own part at 120 pictures a second, against the same time with nothing to do.
        let feed = Feed(), idle = used, rest = up; try? await Task.sleep(nanoseconds: 1_000_000_000)
        let still = (used - idle) / (up - rest), t = up, u = used; feed.go()
        var load = Reflex(start: up, seconds: min(long, 10), asked: feed.middle); _ = await load.run(feed); feed.stop()
        let share = (used - u) / (up - t) - still
        check("load: \(show(Double(feed.frames) / (up - t), 0)) pictures of 756x491 a second, \(Int(Double(load.presses) / (up - t) * 60)) presses a minute, \(load.ms) ms from the picture, \(load.presses - feed.hits) beside it: \(show(share * 100)) % of one core for the finder, the engine, the rules and the hand", share < 0.2 && load.presses - feed.hits <= 1)
        // 3. The whole reflex on the live page. The last time as on a slow day: each picture comes 40 ms late, and the look before a press takes 45 ms.
        for (mode, late, look) in [("grid", 0, 0.012), ("busy", 0, 0.012), ("two", 0, 0.012), ("balls", 0, 0.012), ("grid", 0.04, 0.045)] as [(String, Double, Double)] {
            _ = await room.js("start('\(mode)')"); room.late = late; room.look = look; try? await Task.sleep(nanoseconds: 200_000_000)
            guard let i = await room.picture(), let spot = (try? await room.web.evaluateJavaScript("(()=>{const b=document.querySelector('.on,.ball').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()")) as? [Double],
                  let l = Room.dots(i, 1, { Spots.learn($0, at: CGPoint(x: spot[0], y: spot[1]), area: area) }) else { check("\(mode): it cannot be learned", false); continue }
            room.shots = []; room.finds = []; room.way = []; room.steps = 0; _ = await room.picture(0)     // nothing from the page before
            room.film(l.look, scale: max(0.5, min(2, 10 / min(l.look.size.width, l.look.size.height))))
            var r = Reflex(start: up, seconds: long, asked: CGPoint(x: spot[0], y: spot[1]))
            let u = used, why = await r.run(room), all = (used - u) / long; room.cut()
            try? await Task.sleep(nanoseconds: 150_000_000)     // the last click may still be on its way into the page
            let at = (try? await room.web.evaluateJavaScript("S.at||''")) as? String ?? ""
            let s = await room.js("0"), n = s["n"] ?? 0, miss = s["miss"] ?? 0
            check("reflex \((late > 0 ? "slow" : mode).padding(toLength: 5, withPad: " ", startingAt: 0)): \(Int(n)) hits and \(Int(miss)) misses in \(show(long, 0)) s = \(Int(n / long * 60)) a minute, \(Int((s["ms"] ?? 0) / max(1, n))) ms from the page's own clock, \(r.ms) ms from the picture; a picture took \(show(middle(room.shots))) ms, the finder \(show(middle(room.finds), 2)) ms, \(middle(room.way.map(Double.init)).rounded()) steps on the way, \(show(all * 100, 0)) % of one core with WebKit's pictures; \(why)\(at.isEmpty ? "" : "; missed at \(at)")\(Int(n) == r.presses ? "" : "; \(r.presses) presses")", n > long * 2 && miss == 0 && Int(n) == r.presses)
        }
        if CommandLine.arguments.count > 2 { await arena(URL(fileURLWithPath: CommandLine.arguments[2]), CommandLine.arguments.count > 3 ? Int(CommandLine.arguments[3]) ?? 10 : Int(long)) }
        print(bad == 0 ? "reflex on a page: ALL GOOD" : "reflex on a page: \(bad) BAD"); exit(bad == 0 ? 0 : 1)
    }
    /// The click test of the arena, the page the other helpers were measured with. It keeps its own time.
    @MainActor static func arena(_ file: URL, _ long: Int) async {
        let room = Room(), square = "(()=>{const b=document.querySelector('.grid .on').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()"
        await room.load(URL(string: file.absoluteString + "?run=reflex&only=clicks&long=\(long)")!)
        _ = try? await room.web.evaluateJavaScript("document.querySelector('button.main').click()"); try? await Task.sleep(nanoseconds: 400_000_000)
        guard let i = await room.picture(), let spot = (try? await room.web.evaluateJavaScript(square)) as? [Double], let l = Room.dots(i, 1, { Spots.learn($0, at: CGPoint(x: spot[0], y: spot[1]), area: area) }) else { return check("arena: no square", false) }
        room.film(l.look, scale: max(0.5, min(2, 10 / min(l.look.size.width, l.look.size.height))))
        var r = Reflex(start: up, seconds: Double(long) + 1, asked: CGPoint(x: spot[0], y: spot[1])); let why = await r.run(room); room.cut()
        let said = (try? await room.web.evaluateJavaScript("[...document.querySelectorAll('.nums p')].map(p=>p.innerText.replace(/\\s+/g,' ')).join(', ')")) as? String ?? "", miss = (try? await room.web.evaluateJavaScript("(notes.concat(window.sent||[])).filter(n=>n.kind==='miss').length")) as? Int ?? -1
        check("arena: \(said), \(miss) misses, \(r.presses) presses; \(why)", miss == 0 && r.presses > long * 5)
    }
    static func main() {
        let app = NSApplication.shared; app.setActivationPolicy(.prohibited)
        Task { @MainActor in await run(CommandLine.arguments.count > 1 ? Double(CommandLine.arguments[1]) ?? 8 : 8) }
        app.run()
    }
}
