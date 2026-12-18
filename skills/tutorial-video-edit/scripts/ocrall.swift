// Dump every recognised text line with its box, normalised 0-1 (origin top-left).
// usage: ocrall img1.png [img2.png ...]  ->  <file>\t<x>\t<y>\t<w>\t<h>\t<text>
import Foundation
import Vision
import AppKit
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: cg).perform([req])
    for obs in req.results ?? [] {
        guard let c = obs.topCandidates(1).first else { continue }
        let b = obs.boundingBox
        print(String(format: "%@\t%.4f\t%.4f\t%.4f\t%.4f\t%@", (path as NSString).lastPathComponent,
                     b.minX, 1 - b.maxY, b.width, b.height, c.string))
    }
}
