//
//  Created by Nupzil on 2026/3/27.
//
//  Copyright © 2026 Nupzil <vvgvjks@gmail.com>.
//
//  Permission is hereby granted, free of charge, to any person obtaining a copy
//  of this software and associated documentation files (the "Software"), to deal
//  in the Software without restriction, including without limitation the rights
//  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
//  copies of the Software, and to permit persons to whom the Software is
//  furnished to do so, subject to the following conditions:
//
//  The above copyright notice and this permission notice
//  (including the next paragraph) shall be included in all copies or substantial
//  portions of the Software.
//
//  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF
//  ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
//  MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
//  EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR
//  OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
//  FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
//  THE SOFTWARE.
//

import AVFoundation
import Combine
import Foundation

protocol MediaPlaybackStateProviding: AnyObject {
    var isLoadingPublisher: AnyPublisher<Bool, Never> { get }
    var isPlayingPublisher: AnyPublisher<Bool, Never> { get }
    var durationPublisher: AnyPublisher<TimeInterval, Never> { get }
    var currentTimePublisher: AnyPublisher<TimeInterval, Never> { get }
    var bufferTimePublisher: AnyPublisher<TimeInterval, Never> { get }
}

final class VideoPlayerManager: ObservableObject {
    static let shared = VideoPlayerManager()

    @Published var isPlaying: Bool = false
    @Published var currentTime: Double = 0
    @Published var duration: Double = 0
    @Published var bufferTime: Double = 0
    @Published var playbackRate: Float = 1.0
    @Published var status: AVPlayerItem.Status = .unknown
    @Published var isFinished: Bool = false
    @Published var isLoading: Bool = false // 正在缓冲/加载

    private(set) var isSeeking = false // 锁定标记

    private(set) var player: AVPlayer = .init()
    private var timeObserver: Any?
    private var cancellables = Set<AnyCancellable>()
    private var statusObserver: NSKeyValueObservation?
    private var bufferObserver: NSKeyValueObservation?

    var currentPlayingURL: URL? {
        return (player.currentItem?.asset as? AVURLAsset)?.url
    }

    private init() {
        configureAudioSession()
        setupNotifications()
        setupTimeObserver()

        player.publisher(for: \.rate)
            .sink { [weak self] rate in
                self?.isPlaying = rate != 0
                self?.playbackRate = rate
            }
            .store(in: &cancellables)

        player.publisher(for: \.currentItem?.isPlaybackBufferEmpty)
            .receive(on: DispatchQueue.main)
            .sink { [weak self] isEmpty in
                self?.isLoading = isEmpty ?? false
            }
            .store(in: &cancellables)
    }

    deinit {
        stop()
    }

    func play(url: URL? = nil, atTime: Double = 0) {
        if let url = url {
            if (player.currentItem?.asset as? AVURLAsset)?.url == url {
                if atTime > 0 {
                    seek(to: atTime)
                }
                player.play()
                return
            }
            prepareNewItem(with: url, atTime: atTime)
        } else {
            player.play()
            player.rate = playbackRate
        }
    }

    func seek(to seconds: Double, completion: ((Bool) -> Void)? = nil) {
        guard !seconds.isNaN && !seconds.isInfinite, !isSeeking else { return }
        pause()
        // 1. 立即进入锁定状态
        isSeeking = true
        // 2. 预先更新 UI 上的当前时间（让用户感觉瞬间响应）
        currentTime = seconds
        let targetTime = CMTime(seconds: seconds, preferredTimescale: 600)
        player.seek(to: targetTime, toleranceBefore: .zero, toleranceAfter: .zero) { [weak self] finished in
            DispatchQueue.main.async {
                self?.isSeeking = false
                self?.player.play()
                completion?(finished)
            }
        }
    }

    func pause() {
        player.pause()
    }

    func stop() {
        player.pause()
        clearCurrentItem()
    }

    func step(by seconds: Double) {
        let current = player.currentTime().seconds
        seek(to: max(0, min(current + seconds, duration)))
    }

    func setSpeed(_ speed: Float) {
        playbackRate = speed
        if isPlaying { player.rate = speed }
    }
}

extension VideoPlayerManager {
    private func configureAudioSession() {
        do {
            // .playback 模式支持后台播放和画中画
            // 但如果遵循用户侧边静音开关，可以不传任何 option，或根据你的“静音不发声”逻辑动态调整
            try AVAudioSession.sharedInstance().setCategory(.playback, mode: .moviePlayback)
            try AVAudioSession.sharedInstance().setActive(true)
        } catch {
            print("AudioSession 配置失败: \(error)")
        }
    }

    private func prepareNewItem(with url: URL, atTime: Double = 0) {
        clearCurrentItem()

        isLoading = true
        isFinished = false

        let item = AVPlayerItem(url: url)

        // 针对画中画优越性的设置：允许自动选择最佳的分辨率
        item.preferredForwardBufferDuration = 5

        // 监听状态
        statusObserver = item.observe(\.status, options: [.new]) { [weak self] item, _ in
            guard let self = self else { return }

            DispatchQueue.main.async {
                self.status = item.status
                if item.status == .readyToPlay {
                    self.duration = item.duration.seconds
                    self.isLoading = false

                    if atTime > 0 {
                        self.seek(to: atTime) { _ in
                            self.player.play()
                            self.player.rate = self.playbackRate // 应用倍速
                        }
                    } else {
                        self.player.play()
                        self.player.rate = self.playbackRate
                    }
                    self.setupTimeObserver()
                } else if item.status == .failed {
                    self.isLoading = false
                    print("播放失败: \(String(describing: item.error))")
                }
            }
        }

        // 监听缓冲
        bufferObserver = item.observe(\.loadedTimeRanges, options: [.new]) { [weak self] item, _ in
            guard let range = item.loadedTimeRanges.first?.timeRangeValue else { return }
            let seconds = CMTimeGetSeconds(CMTimeRangeGetEnd(range))
            DispatchQueue.main.async {
                self?.bufferTime = seconds
            }
        }

        player.replaceCurrentItem(with: item)
        player.play()
    }

    private func clearCurrentItem() {
        if let observer = timeObserver {
            player.removeTimeObserver(observer)
            timeObserver = nil
        }
        statusObserver?.invalidate()
        bufferObserver?.invalidate()
        player.replaceCurrentItem(with: nil)
        currentTime = 0
        duration = 0
        bufferTime = 0
    }

    private func setupTimeObserver() {
        let interval = CMTime(seconds: 0.5, preferredTimescale: 600)
        timeObserver = player.addPeriodicTimeObserver(forInterval: interval, queue: .main) { [weak self] time in
            guard let self = self else { return }

            // 如果正在 Seek，无视播放器返回的旧时间点，防止 UI 闪烁
            guard !self.isSeeking else { return }

            // 关键守卫：如果当前 item 没了，说明正在执行清理，直接无视这次回调
            guard let item = self.player.currentItem, item.status == .readyToPlay else {
                return
            }

            let seconds = time.seconds
            // 只有当有效时才更新 Published 属性
            if !seconds.isNaN {
                self.currentTime = seconds
            }
        }
    }

    private func setupNotifications() {
        NotificationCenter.default.publisher(for: .AVPlayerItemDidPlayToEndTime)
            .sink { [weak self] _ in
                self?.isFinished = true
                self?.isPlaying = false
            }
            .store(in: &cancellables)
    }
}

extension VideoPlayerManager: MediaPlaybackStateProviding {
    var isLoadingPublisher: AnyPublisher<Bool, Never> {
        $isLoading.eraseToAnyPublisher()
    }

    var isPlayingPublisher: AnyPublisher<Bool, Never> {
        $isPlaying.eraseToAnyPublisher()
    }

    var durationPublisher: AnyPublisher<TimeInterval, Never> {
        $duration.eraseToAnyPublisher()
    }

    var currentTimePublisher: AnyPublisher<TimeInterval, Never> {
        $currentTime.eraseToAnyPublisher()
    }

    var bufferTimePublisher: AnyPublisher<TimeInterval, Never> {
        $bufferTime.eraseToAnyPublisher()
    }
}
