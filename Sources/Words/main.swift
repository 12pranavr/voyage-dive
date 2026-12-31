import CryptoKit
import Foundation
import JavaScriptCore

// JarvisWords FOLDER
// The Kannada ears: TinyASR by Telegram (Apache 2.0), a speech model of 40 MB. A program of its own inside Jarvis.app, for two reasons: its engine only is quick when it may make machine code, which the app
// that holds the microphone shall not be allowed; and when it goes, all of its memory goes with it. It opens no microphone, no file but its three and no line to anywhere: sound comes in, words go out.
// In: how many numbers follow (4 bytes), then the sound as 32 bit floats, one channel, 16000 a second. Out: one line of JSON each. It ends when nobody is at the other end any more.

func out(_ d: [String: Any]) { if let j = try? JSONSerialization.data(withJSONObject: d) { FileHandle.standardOutput.write(j + [10]) } }
func give(_ why: String) -> Never { out(["why": why]); exit(1) }
/// Exactly so many bytes, or nil when the other side is gone.
func take(_ n: Int, _ into: UnsafeMutableRawPointer) -> Bool {
    var had = 0
    while had < n { let k = read(0, into + had, n - had); if k < 0, errno == EINTR { continue }; if k <= 0 { return false }; had += k }
    return true
}

guard CommandLine.arguments.count == 2 else { give("JarvisWords FOLDER") }
signal(SIGPIPE, SIG_IGN)
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
/// The engine and the model run only when they are exactly the ones that were tried. `get-kannada` fetches them.
func file(_ name: String, _ sha: String) -> Data {
    guard let d = try? Data(contentsOf: folder.appending(path: name), options: .mappedIfSafe) else { give("\(name) is not there") }
    guard SHA256.hash(data: d).map({ String(format: "%02x", $0) }).joined() == sha else { give("\(name) is not the file that was expected") }
    return d
}
let engine = file("tinyasr.wasm", "feaf674f85b66ff80243397f3c10f103d5eef92ffae277490601ea45af2eb0e7")

let js = JSContext()!
var wrong = ""
js.exceptionHandler = { _, e in wrong = e?.toString() ?? "?" }
js.setObject({ ProcessInfo.processInfo.systemUptime } as @convention(block) () -> Double, forKeyedSubscript: "now" as NSString)
func run(_ s: String) -> JSValue { js.evaluateScript(s) }
/// Shows these bytes to the script as `given`, without a copy, for as long as `work` takes.
func show(_ p: UnsafeRawBufferPointer, _ work: () -> Void) {
    let b = JSObjectMakeArrayBufferWithBytesNoCopy(js.jsGlobalContextRef, UnsafeMutableRawPointer(mutating: p.baseAddress!), p.count, { _, _ in }, nil, nil)
    js.setObject(JSValue(jsValueRef: b, in: js), forKeyedSubscript: "given" as NSString); work(); _ = run("given = null")
}
/// These bytes into the engine's own memory. Its memory moves when it grows, so the place is looked up after it was asked for.
func put(_ p: UnsafeRawBufferPointer, _ name: String) {
    show(p) { _ = run("\(name) = x.tinyasr_alloc(\(p.count)); if (!\(name)) throw new Error('no memory'); new Uint8Array(x.memory.buffer).set(new Uint8Array(given), \(name))") }
}
var made = false
engine.withUnsafeBytes { p in show(p) { made = run("var x = new WebAssembly.Instance(new WebAssembly.Module(new Uint8Array(given)), {env: {now}}).exports; true").toBool() } }
if !made { give("the engine of the Kannada ears does not start: \(wrong)") }
_ = run("""
var A, V, P, M, L, E = x.tinyasr_alloc(512);
function str(p) { var m = new Uint8Array(x.memory.buffer), s = ''; while (p && m[p]) s += String.fromCharCode(m[p++]); return decodeURIComponent(escape(s)); }
// The second, better pass over a whole recording. Its words are only final once all the sound is there.
function hear(n) {
    var f = x.tinyasr_file_new(M, L, 0, E, 512), w = [], r; if (!f) throw new Error(str(E));
    try { x.tinyasr_file_push(f, P, n); x.tinyasr_file_finish(f); while ((r = x.tinyasr_file_next(f))) for (var q of JSON.parse(str(r))) w.push(q.text); } finally { x.tinyasr_file_free(f); x.tinyasr_dealloc(P, n * 4); }
    return w.join(' ');
}
""")
if !wrong.isEmpty { give("the engine of the Kannada ears does not start: \(wrong)") }
do {
    let a = file("ta-te-kn-ml.tzf", "f00f25e36f8c93b2fa5dc013551082da6084efc23154eab9f60aaf35500659e4"), v = file("silero_vad.onnx", "f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31")
    a.withUnsafeBytes { put($0, "A") }; v.withUnsafeBytes { put($0, "V") }
    if !wrong.isEmpty { give("the model of the Kannada ears finds no room: \(wrong)") }
    let said = run("M = x.tinyasr_load(A, \(a.count), V, \(v.count), E, 512); x.tinyasr_dealloc(A, \(a.count)); x.tinyasr_dealloc(V, \(v.count)); M ? '' : str(E)").toString() ?? "?"
    if !said.isEmpty || !wrong.isEmpty { give("the model of the Kannada ears cannot be read: \(said)\(wrong)") }
    [UInt8]("kn\0".utf8).withUnsafeBytes { put($0, "L") }
}

/// Without a little silence in front it takes a voice that begins at once for noise, and now and then writes nothing at all.
let quiet = 8000, longest = 30 * 16000
func words(_ sound: [Float]) -> [String: Any] {
    let began = ProcessInfo.processInfo.systemUptime, s = [Float](repeating: 0, count: quiet) + sound.map { $0.isFinite ? max(-1, min(1, $0)) : 0 }; wrong = ""
    s.withUnsafeBytes { put($0, "P") }
    let text = run("hear(\(s.count))").toString() ?? ""
    return wrong.isEmpty ? ["text": text, "ms": Int((ProcessInfo.processInfo.systemUptime - began) * 1000)] : ["why": wrong]
}
for _ in 0..<2 { _ = words((0..<16000).map { sinf(Float($0) / 9) / 9 }) }     // the first pieces take longest, so these are made-up ones
out(["ready": true])
while true {
    var n: UInt32 = 0
    guard take(4, &n) else { exit(0) }
    guard n > 0, n <= longest else { give("too much sound at once") }
    var s = [Float](repeating: 0, count: Int(n))
    guard s.withUnsafeMutableBytes({ take($0.count, $0.baseAddress!) }) else { exit(0) }
    autoreleasepool { out(words(s)) }
}
