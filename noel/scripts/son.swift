// swift son.swift <video.mp4> <son.m4a> <sortie.mp4> : colle le son sur l'image, sans réencoder
import AVFoundation
let a = CommandLine.arguments, c = AVMutableComposition(), v = AVURLAsset(url: URL(fileURLWithPath: a[1])), s = AVURLAsset(url: URL(fileURLWithPath: a[2])), o = URL(fileURLWithPath: a[3])
try! c.addMutableTrack(withMediaType: .video, preferredTrackID: 1)!.insertTimeRange(CMTimeRange(start: .zero, duration: v.duration), of: v.tracks(withMediaType: .video)[0], at: .zero)
try! c.addMutableTrack(withMediaType: .audio, preferredTrackID: 2)!.insertTimeRange(CMTimeRange(start: .zero, duration: min(v.duration, s.duration)), of: s.tracks(withMediaType: .audio)[0], at: .zero)
try? FileManager.default.removeItem(at: o); let e = AVAssetExportSession(asset: c, presetName: AVAssetExportPresetPassthrough)!; e.outputURL = o; e.outputFileType = .mp4; e.shouldOptimizeForNetworkUse = true
let q = DispatchSemaphore(value: 0); e.exportAsynchronously { q.signal() }; q.wait(); print(e.status == .completed ? "ok" : "\(String(describing: e.error))")
