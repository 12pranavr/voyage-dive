import AppKit
import AVFoundation

/// A mask that is there on the screen and missing in every picture and film of it. It is one black frame that macOS was asked to protect from capture. On the screen it covers the page as a whole, so all of the page is seen. In a capture the frame is left out, and with it what lies under it.
@MainActor public final class Veil {
    public let layer = AVSampleBufferDisplayLayer(), since = ProcessInfo.processInfo.systemUptime
    public init() { layer.videoGravity = .resize; layer.preventsCapture = true; look() }
    /// Without its frame the mask is empty, and then the owner would see nothing either. So the frame is given again whenever it is gone, for example after the Mac slept.
    @discardableResult public func look() -> Bool {
        let r = layer.sampleBufferRenderer
        if r.status == .failed || r.requiresFlushToResumeDecoding { r.flush() }
        if !layer.isReadyForDisplay, let f = Self.frame { r.enqueue(f) }
        return layer.isReadyForDisplay
    }
    static let frame: CMSampleBuffer? = {
        var p: CVPixelBuffer?, form: CMVideoFormatDescription?, out: CMSampleBuffer?, time = CMSampleTimingInfo(duration: .invalid, presentationTimeStamp: .zero, decodeTimeStamp: .invalid)
        guard CVPixelBufferCreate(nil, 16, 16, kCVPixelFormatType_32BGRA, [kCVPixelBufferIOSurfacePropertiesKey: [:] as CFDictionary] as CFDictionary, &p) == kCVReturnSuccess, let p else { return nil }
        CVPixelBufferLockBaseAddress(p, [])
        if let base = CVPixelBufferGetBaseAddress(p) { var black: UInt32 = 0xFF00_0000; memset_pattern4(base, &black, CVPixelBufferGetBytesPerRow(p) * 16) }     // blue, green, red, and full cover
        CVPixelBufferUnlockBaseAddress(p, [])
        CMVideoFormatDescriptionCreateForImageBuffer(allocator: nil, imageBuffer: p, formatDescriptionOut: &form)
        guard let form else { return nil }
        CMSampleBufferCreateReadyWithImageBuffer(allocator: nil, imageBuffer: p, formatDescription: form, sampleTiming: &time, sampleBufferOut: &out)
        if let out, let notes = CMSampleBufferGetSampleAttachmentsArray(out, createIfNecessary: true) as? [NSMutableDictionary] { notes.first?[kCMSampleAttachmentKey_DisplayImmediately] = true }
        return out
    }()
}

/// What the page lies in. The veil is over it only while others may see this screen.
public final class Sheet: NSView {
    public private(set) var veil: Veil?
    public override var isFlipped: Bool { true }
    public override func layout() { super.layout(); fit() }
    public func cover(_ on: Bool) { veil = on ? Veil() : nil; layer?.mask = veil?.layer; fit() }
    private func fit() { CATransaction.begin(); CATransaction.setDisableActions(true); veil?.layer.frame = bounds; CATransaction.commit() }
}
