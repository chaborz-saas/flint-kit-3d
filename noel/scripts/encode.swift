// swift encode.swift <dossier d'images> <ips> <sortie.mp4> [répétitions]
import AVFoundation; import AppKit
let a = CommandLine.arguments, d = a[1], fps = Int32(a[2])!, out = URL(fileURLWithPath: a[3]), rep = a.count > 4 ? Int(a[4])! : 1
let fs = try! FileManager.default.contentsOfDirectory(atPath: d).filter { $0.hasSuffix(".png") || $0.hasSuffix(".jpg") }.sorted()
func img(_ f: String) -> CGImage { let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: d + "/" + f) as CFURL, nil)!; return CGImageSourceCreateImageAtIndex(s, 0, nil)! }
let i0 = img(fs[0]), w = i0.width / 2 * 2, h = i0.height / 2 * 2
try? FileManager.default.removeItem(at: out)
let wr = try! AVAssetWriter(outputURL: out, fileType: .mp4)
let inp = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: w, AVVideoHeightKey: h,
  AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2, AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2, AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2],
  AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 9_000_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel]])
let ad = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: inp, sourcePixelBufferAttributes: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h])
wr.add(inp); wr.startWriting(); wr.startSession(atSourceTime: .zero)
var n: Int64 = 0
for _ in 0..<rep { for f in fs { autoreleasepool {
  while !inp.isReadyForMoreMediaData { usleep(2000) }
  var pb: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, ad.pixelBufferPool!, &pb); CVPixelBufferLockBaseAddress(pb!, [])
  let c = CGContext(data: CVPixelBufferGetBaseAddress(pb!), width: w, height: h, bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(pb!), space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
  c.draw(img(f), in: CGRect(x: 0, y: 0, width: w, height: h)); CVPixelBufferUnlockBaseAddress(pb!, [])
  ad.append(pb!, withPresentationTime: CMTime(value: n, timescale: fps)); n += 1 } } }
inp.markAsFinished(); let s = DispatchSemaphore(value: 0); wr.finishWriting { s.signal() }; s.wait(); print(out.lastPathComponent, n, "images", w, h)
