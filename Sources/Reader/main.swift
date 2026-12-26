import AppKit
import PDFKit
import Vision

// The words of a PDF or a picture, for the client folders. Everything in it is part of macOS and runs on this Mac only. It has no permission.
//  bin/reader FILE
func seen(_ image: CGImage) -> String {
    let ask = VNRecognizeTextRequest(); ask.recognitionLevel = .accurate; ask.usesLanguageCorrection = true; ask.automaticallyDetectsLanguage = true
    try? VNImageRequestHandler(cgImage: image).perform([ask])
    return (ask.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
}

guard CommandLine.arguments.count > 1 else { exit(1) }
let file = URL(fileURLWithPath: CommandLine.arguments[1]); var out: [String] = [], length = 0
if file.pathExtension.lowercased() == "pdf" {
    guard let pdf = PDFDocument(url: file), !pdf.isLocked else { exit(2) }
    for i in 0..<min(pdf.pageCount, 60) where length < 80000 {
        guard let page = pdf.page(at: i) else { continue }
        var words = page.string ?? ""
        if words.trimmingCharacters(in: .whitespacesAndNewlines).count < 12, i < 15 {     // a scan has no words in it, only a picture of them
            let box = page.bounds(for: .mediaBox), k = 2000 / max(box.width, box.height, 1)
            if let c = page.thumbnail(of: NSSize(width: box.width * k, height: box.height * k), for: .mediaBox).cgImage(forProposedRect: nil, context: nil, hints: nil) { words = seen(c) }
        }
        out.append(words); length += words.count
    }
} else if let source = CGImageSourceCreateWithURL(file as CFURL, nil), let image = CGImageSourceCreateThumbnailAtIndex(source, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceThumbnailMaxPixelSize: 3000, kCGImageSourceCreateThumbnailWithTransform: true] as CFDictionary) {
    out.append(seen(image))
} else { exit(2) }
print(out.joined(separator: "\n"))
