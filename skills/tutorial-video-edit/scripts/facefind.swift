// Find the largest face in each image (Apple Vision), normalised 0-1, origin top-left.
// usage: facefind img1.png [img2.png ...]
//   -> <file>\t<x>\t<y>\t<w>\t<h>\t<chinY>\t<eyeY>\t<cx>
// x/y/w/h = face box; chinY = lowest point of the face contour; eyeY = mean eye height; cx = nose/centre x.
// Prints "<file>\tnone" when no face is found.
import Foundation
import Vision
import AppKit
for path in CommandLine.arguments.dropFirst() {
    let name = (path as NSString).lastPathComponent
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("\(name)\tnone"); continue }
    let req = VNDetectFaceLandmarksRequest()
    try? VNImageRequestHandler(cgImage: cg).perform([req])
    guard let f = (req.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }) else { print("\(name)\tnone"); continue }
    let b = f.boundingBox
    // landmark points are normalised to the face box (origin bottom-left)
    func toImg(_ p: CGPoint) -> CGPoint { CGPoint(x: b.minX + p.x * b.width, y: 1 - (b.minY + p.y * b.height)) }
    var chin = 1 - b.minY, eye = 1 - (b.minY + 0.62 * b.height), cx = b.midX
    if let c = f.landmarks?.faceContour?.normalizedPoints, !c.isEmpty { chin = c.map { toImg($0).y }.max()! }
    if let l = f.landmarks?.leftEye?.normalizedPoints, let r = f.landmarks?.rightEye?.normalizedPoints, !l.isEmpty, !r.isEmpty {
        let ys = (l + r).map { toImg($0).y }; eye = ys.reduce(0, +) / Double(ys.count)
    }
    if let n = f.landmarks?.noseCrest?.normalizedPoints, !n.isEmpty { cx = n.map { toImg($0).x }.reduce(0, +) / Double(n.count) }
    print(String(format: "%@\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f", name, b.minX, 1 - b.maxY, b.width, b.height, chin, eye, cx))
}
