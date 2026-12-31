# Credits

The screen control comes from **OsmoDive** by shreyvaughn (https://github.com/shreyvaughn/osmodive, MIT, version 0.8.0, commit 2a13713). See `LICENSE`.

- `Sources/HandsCore/` is from its `DiveCore`, except `Policy.swift` and `Line.swift`. `Model.swift`, `Safety.swift` and `Glimpse.swift` were changed.
- `Sources/VoyageHands/Screen.swift` and `Input.swift` are adapted from its app. The click, typing and by-name rules in `Hands.swift` are adapted from its `Engine.swift`.
- `Tests/HandsCoreTests/OriginalTests.swift` holds its tests for those parts.

OsmoDive in turn credits OpenSkydive by nafisfaysal, OpenSkydive by Nexting, Freefall and Opensky, all MIT.

Not taken over: its microphone and speech code, its own AI connection, usage tracking and updater. The ears, the drawings and the pictures of the screen are new here.
Not made or approved by OpenAI, Anthropic, Apple, Marvel or the OsmoDive author.

The idea of pressing browser buttons directly through macOS Accessibility, instead of moving the mouse to them, comes from **Freefall** by walidboulanouar (https://github.com/walidboulanouar/freefall, MIT). No code was copied, only the approach: try the button's own press first, and fall back to a normal click only when that is not possible.

The Kannada ears use **TinyASR** by Telegram and dkaraush (https://github.com/dkaraush/tinyasr, commit c2e03f2, and https://huggingface.co/TelegramMessenger/TinyASR, commit 0b8ad96, Apache License 2.0; its models were trained mainly on YODAS v3, CC BY 3.0) and **Silero VAD** (https://github.com/snakers4/silero-vad, MIT). They are not part of this repository, `get-kannada` fetches them. How the engine wants to be asked was learned from its header and its web page; the code in `Sources/Words` was written new.

The second ears, for Kannada, Telugu, Hindi and Tamil, use **IndicConformer** by AI4Bharat, IIT Madras (MIT), in the Core ML form by harikanth (https://huggingface.co/harikanth/indic-conformer-600m-multilingual-coreml, MIT, commit 942f796). The model is not part of this repository, `get-indic` fetches it. How its sound features and its answers are read was learned from **IndicSpeech** by harikanthl (https://github.com/harikanthl/IndicSpeech, Apache-2.0), whose features come from **Muesli** by Pranav Hari (https://github.com/Muesli-HQ/muesli, MIT). `Sources/Jarvis/Indic.swift` is written anew after them.

The better second ears use **Indic-Transcribe-Flex** by Bodhan AI / AI4Bharat, IIT Madras (Indic Open Model License 1.0, © 2026 IITM BODHAN-AI FOUNDATION; it goes back to Canary-1B-v2 by NVIDIA, CC BY 4.0), in the Core ML form by Muesli-HQ (https://huggingface.co/Muesli-HQ/indic-transcribe-flex-coreml, commit 226cf58). The model is not part of this repository, `get-bodhan` fetches it. Its licence allows own use without a fee, also in a company. Whoever passes the model on, or lets others use it over a network, has to read it first. How the model wants to be asked, its sound features and the way to English letters were learned from **Muesli** (see above, MIT, version 0.8.5). `Sources/Listening/Bodhan.swift` is written anew after it.

Built with Indic-Transcribe-Flex from Bodhan AI / AI4Bharat.

How `Sources/Calls` asks macOS for the sound of other programs, and how such a tap is put together, was learned from **AudioCap** by Guilherme Rambo (https://github.com/insidegui/AudioCap, BSD 2-Clause). The code was written new.
