// Jarvis Start: a small app that starts Jarvis together with this Mac, and once more should it ever break down.
// It is an app of its own because macOS gives its yes for a folder to an app. Jarvis may lie in Downloads, and it finds files on the desktop and in Documents as well. So macOS asks for these three, once, in this name.
// That yes belongs to exactly this build. So it stays as it is, and nothing that may change later belongs in here.
//   without a word   starts jarvis.py and leaves when that leaves
//   ask              only lets macOS ask for the three folders, and writes down what came of it
import Foundation

let home = NSHomeDirectory(), kept = home + "/Library/Application Support/VoyageDive/", folder = Bundle.main.object(forInfoDictionaryKey: "JarvisFolder") as? String ?? home + "/Downloads/voyage-dive", program = folder + "/jarvis.py"     // build-app writes down where the project lies

func say(_ text: String) {
    let clock = DateFormatter(); clock.locale = Locale(identifier: "en_US_POSIX"); clock.dateFormat = "HH:mm:ss"
    let line = Array("\(clock.string(from: Date())) start: \(text)\n".utf8), f = open(kept + "jarvis.out", O_WRONLY | O_APPEND | O_CREAT, 0o600)
    if f >= 0 { _ = write(f, line, line.count); close(f) }
}

/// The first look into such a folder makes macOS ask its owner, and the look waits for the answer.
func may(_ folder: String) -> Bool {
    guard let d = opendir(home + "/" + folder) else { return false }
    defer { closedir(d) }
    return readdir(d) != nil
}

/// Without that yes Spotlight says nothing about a folder, and no error either. So the number of files tells whether it counts there too.
func found(_ folder: String) -> String {
    let p = Process(), out = Pipe(); p.executableURL = URL(fileURLWithPath: "/usr/bin/mdfind"); p.arguments = ["-count", "-onlyin", home + "/" + folder, "kMDItemContentTypeTree == \"public.data\""]; p.standardOutput = out; p.standardError = FileHandle.nullDevice
    guard (try? p.run()) != nil else { return "?" }
    return String(decoding: out.fileHandleForReading.readDataToEndOfFile(), as: UTF8.self).trimmingCharacters(in: .whitespacesAndNewlines)
}

if CommandLine.arguments.dropFirst().first == "ask" {
    for folder in ["Downloads", "Documents", "Desktop"] { say(may(folder) ? "I may look into \(folder), and Spotlight tells of \(found(folder)) files there" : "I may not look into \(folder)") }
    exit(0)
}

func copy(_ text: String) -> UnsafeMutablePointer<CChar>? { strdup(text) }     // written out, because an older Swift does not find the type by itself

var child: pid_t = 0, over = false
for s in [SIGTERM, SIGINT, SIGHUP] { signal(s) { _ in over = true; if child > 0 { kill(child, SIGTERM) } } }     // Jarvis takes its signs away before it leaves

let f = open(program, O_RDONLY)
if f < 0 { say("I cannot read \(program): \(String(cString: strerror(errno)))"); exit(0) }     // to try that again every few seconds would help nobody
close(f); chdir(kept)

var ends: [Date] = []
while !over {
    var around = ProcessInfo.processInfo.environment; around["LC_CTYPE"] = "UTF-8"
    let words = [copy("/usr/bin/python3"), copy(program), nil], names = around.map { copy("\($0.key)=\($0.value)") } + [nil]
    var p: pid_t = 0, status: Int32 = 0
    let wrong = posix_spawn(&p, "/usr/bin/python3", nil, nil, words, names)
    (words + names).forEach { free($0) }
    if wrong != 0 { say("Python does not start: \(String(cString: strerror(wrong)))"); break }
    child = p; if over { kill(p, SIGTERM) }
    while waitpid(p, &status, 0) < 0 && errno == EINTR {}
    child = 0
    if status == 0 || over { break }     // it left because somebody told it to
    ends = ends.filter { $0.timeIntervalSinceNow > -600 } + [Date()]
    if ends.count > 4 { say("Jarvis broke down five times within ten minutes, so I leave it"); break }
    say("Jarvis broke down (\(status)), so I start it again"); sleep(3)
}
exit(0)
