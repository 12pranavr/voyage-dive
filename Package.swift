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
        .executableTarget(name: "Jarvis", dependencies: ["HandsCore"]),
        .testTarget(name: "HandsCoreTests", dependencies: ["HandsCore"]),
    ],
    swiftLanguageModes: [.v5]
)
