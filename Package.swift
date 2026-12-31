// swift-tools-version: 6.2
import PackageDescription

let package = Package(
    name: "VoyageDive",
    platforms: [.macOS(.v26)],
    targets: [
        .target(name: "HandsCore"),
        // Holds the Mac permission. Changed as rarely as possible.
        .executableTarget(name: "VoyageHands", dependencies: ["HandsCore"]),
        // Shows things on the screen. Has no permission at all.
        .executableTarget(name: "VoyageStage", dependencies: ["HandsCore"]),
        // The better second ears, a speech model for the languages of India. Without its files nothing of it is used.
        .target(name: "Listening"),
        .executableTarget(name: "Jarvis", dependencies: ["HandsCore", "Listening"]),
        // The Kannada ears, a program of their own inside Jarvis.app. Holds no permission.
        .executableTarget(name: "Words"),
        // Hears the other side of a call: what the program of the call plays. It holds a switch of its own, so it is changed as rarely as possible.
        .executableTarget(name: "Calls", dependencies: ["HandsCore"]),
        // Writes down one recording with them, on the command line. It belongs to no app.
        .executableTarget(name: "SecondEars", dependencies: ["Listening"]),
        .testTarget(name: "HandsCoreTests", dependencies: ["HandsCore"]),
    ],
    swiftLanguageModes: [.v5]
)
