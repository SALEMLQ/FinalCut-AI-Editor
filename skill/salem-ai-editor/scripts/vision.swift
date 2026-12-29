// sae-vision: تحليل بصري محلي بالكامل عبر Apple Vision (لا شبكة).
//   sae-vision scan image1.jpg image2.jpg ...            -> JSON (وجوه، أشخاص، نصوص، تصنيف، بروز)
//   sae-vision track video start duration x y w h [step] -> JSON (تتبع عنصر؛ إحداثيات 0..1 من أعلى اليسار)
import AVFoundation
import AppKit
import Vision

func r(_ v: CGFloat) -> Double { (Double(v) * 10000).rounded() / 10000 }
func box(_ b: CGRect) -> [Double] { [r(b.minX), r(1 - b.maxY), r(b.width), r(b.height)] }
func emit(_ o: Any) { let d = try! JSONSerialization.data(withJSONObject: o); FileHandle.standardOutput.write(d); print("") }
func fail(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }

func scan(_ path: String) -> [String: Any] {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { return ["path": path, "error": "unreadable"] }
    let faces = VNDetectFaceRectanglesRequest(), people = VNDetectHumanRectanglesRequest()
    people.upperBodyOnly = false
    let text = VNRecognizeTextRequest(); text.recognitionLevel = .accurate; text.recognitionLanguages = ["ar-SA", "en-US"]
    let cls = VNClassifyImageRequest(), sal = VNGenerateObjectnessBasedSaliencyImageRequest(), att = VNGenerateAttentionBasedSaliencyImageRequest()
    var errors: [String] = []
    let h = VNImageRequestHandler(cgImage: cg)
    for q in [faces, people, text, cls, sal, att] as [VNRequest] { do { try h.perform([q]) } catch { errors.append("\(type(of: q)): \(error.localizedDescription)") } }
    var out: [String: Any] = ["path": path]
    out["faces"] = (faces.results ?? []).map { box($0.boundingBox) }
    out["people"] = (people.results ?? []).map { box($0.boundingBox) }
    out["text"] = (text.results ?? []).compactMap { o -> [String: Any]? in guard let c = o.topCandidates(1).first, c.confidence > 0.3 else { return nil }; return ["text": c.string, "box": box(o.boundingBox)] }
    out["labels"] = (cls.results ?? []).filter { $0.confidence > 0.25 }.prefix(6).map { [$0.identifier, r(CGFloat($0.confidence))] as [Any] }
    out["objects"] = (sal.results?.first?.salientObjects ?? []).map { box($0.boundingBox) }
    out["attention"] = (att.results?.first?.salientObjects ?? []).map { box($0.boundingBox) }
    if !errors.isEmpty { out["errors"] = errors }
    return out
}

func track(_ a: [String]) {
    guard a.count >= 7, let start = Double(a[1]), let dur = Double(a[2]), let x = Double(a[3]), let y = Double(a[4]), let w = Double(a[5]), let h = Double(a[6]) else { fail("track video start duration x y w h [step]") }
    let step = a.count > 7 ? Double(a[7]) ?? 0.1 : 0.1
    let gen = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: a[0])))
    gen.appliesPreferredTrackTransform = true; gen.maximumSize = CGSize(width: 1280, height: 1280)
    let tol = CMTime(seconds: step / 2, preferredTimescale: 600); gen.requestedTimeToleranceBefore = tol; gen.requestedTimeToleranceAfter = tol
    var obs = VNDetectedObjectObservation(boundingBox: CGRect(x: x, y: 1 - y - h, width: w, height: h))
    let seq = VNSequenceRequestHandler(); var out: [[String: Any]] = []; var t = 0.0
    while t <= dur + 1e-6 {
        guard let cg = try? gen.copyCGImage(at: CMTime(seconds: start + t, preferredTimescale: 600), actualTime: nil) else { break }
        let q = VNTrackObjectRequest(detectedObjectObservation: obs); q.trackingLevel = .accurate
        try? seq.perform([q], on: cg)
        if let n = q.results?.first as? VNDetectedObjectObservation { obs = n }
        out.append(["t": (t * 1000).rounded() / 1000, "box": box(obs.boundingBox), "confidence": Double(obs.confidence)])
        t += step
    }
    emit(["samples": out])
}

// text <string> <font> <face> <size> <r,g,b> <w> <h> <out.png> : رسم نص عربي/لاتيني عبر CoreText
func text(_ a: [String]) {
    guard a.count == 8, let size = Double(a[3]), let w = Int(a[5]), let h = Int(a[6]) else { fail("text string font face size r,g,b w h out") }
    let c = a[4].split(separator: ",").compactMap { Double($0) }
    let m = NSFontManager.shared.availableMembers(ofFontFamily: a[1])?.first { "\($0[1])" == a[2] }
    guard let font = m.flatMap({ NSFont(name: "\($0[0])", size: size) }) ?? NSFont(name: a[1], size: size) else { fail("font not found: \(a[1]) \(a[2])") }
    let st = NSMutableParagraphStyle(); st.alignment = .center; st.baseWritingDirection = .natural
    let s = NSAttributedString(string: a[0], attributes: [.font: font, .paragraphStyle: st, .foregroundColor: NSColor(srgbRed: c[0], green: c[1], blue: c[2], alpha: 1)])
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let b = s.boundingRect(with: NSSize(width: 100000, height: 100000), options: [.usesLineFragmentOrigin])
    s.draw(with: NSRect(x: (Double(w) - b.width) / 2 - 20, y: (Double(h) - b.height) / 2, width: b.width + 40, height: b.height), options: [.usesLineFragmentOrigin])
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[7]))
    emit(["width": Double(b.width), "overflow": Double(b.width) > Double(w) * 0.92])
}

let args = Array(CommandLine.arguments.dropFirst())
switch args.first {
case "scan": emit(args.dropFirst().map(scan))
case "text": text(Array(args.dropFirst()))
case "track": track(Array(args.dropFirst()))
default: fail("usage: sae-vision scan <images...> | track <video> <start> <duration> <x> <y> <w> <h> [step]")
}
