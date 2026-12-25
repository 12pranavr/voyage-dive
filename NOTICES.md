# Credits

The screen control comes from **OsmoDive** by shreyvaughn (https://github.com/shreyvaughn/osmodive, MIT, version 0.8.0, commit 2a13713). See `LICENSE`.

- `Sources/HandsCore/` is from its `DiveCore`, except `Policy.swift` and `Line.swift`. `Model.swift`, `Safety.swift` and `Glimpse.swift` were changed.
- `Sources/VoyageHands/Screen.swift` and `Input.swift` are adapted from its app. The click, typing and by-name rules in `Hands.swift` are adapted from its `Engine.swift`.
- `Tests/HandsCoreTests/OriginalTests.swift` holds its tests for those parts.

OsmoDive in turn credits OpenSkydive by nafisfaysal, OpenSkydive by Nexting, Freefall and Opensky, all MIT.

Not taken over: its microphone and speech code, its own AI connection, usage tracking and updater. The ears, the drawings and the pictures of the screen are new here.
Not made or approved by OpenAI, Anthropic, Apple, Marvel or the OsmoDive author.

The idea of pressing browser buttons directly through macOS Accessibility, instead of moving the mouse to them, comes from **Freefall** by walidboulanouar (https://github.com/walidboulanouar/freefall, MIT). No code was copied, only the approach: try the button's own press first, and fall back to a normal click only when that is not possible.
