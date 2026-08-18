//
//  Created by Nupzil on 2026/3/29.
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

import UIKit

class VideoSlider: UIControl {
    // MARK: - Properties

    var buffer: Float = 0 { didSet { updateUI() } }
    var progress: Float = 0 { didSet { updateUI() } }

    private let trackLayer = CALayer()
    private let bufferLayer = CALayer()
    private let progressLayer = CALayer()
    private let thumbView = UIView()
    
    private let barHeight: CGFloat = 4
    private let thumbSize: CGFloat = 14
    private let activeBarHeight: CGFloat = 8

    private var isUserInteracting = false
    
    // MARK: - Init

    override init(frame: CGRect) {
        super.init(frame: frame)
        setupUI()
    }
    
    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError() }
    
    private func setupUI() {
        // 配置背景轨道
        trackLayer.backgroundColor = UIColor.systemGray5.cgColor
        layer.addSublayer(trackLayer)
        
        // 配置缓冲轨道
        bufferLayer.backgroundColor = UIColor.systemGray3.cgColor
        layer.addSublayer(bufferLayer)
        
        // 配置播放进度轨道
        progressLayer.backgroundColor = UIColor.systemBlue.cgColor
        layer.addSublayer(progressLayer)
        
        // 配置滑块
        thumbView.backgroundColor = .white
        thumbView.layer.cornerRadius = thumbSize / 2
        thumbView.layer.shadowColor = UIColor.black.cgColor
        thumbView.layer.shadowOpacity = 0.2
        thumbView.layer.shadowRadius = 4
        thumbView.layer.shadowOffset = CGSize.zero
        thumbView.isUserInteractionEnabled = false // 由 Control 统一处理
        thumbView.alpha = 0 // 初始隐藏，拖动或触摸时显示
        addSubview(thumbView)
    }
    
    override func layoutSubviews() {
        super.layoutSubviews()
        let y = (bounds.height - barHeight) / 2
        trackLayer.frame = CGRect(x: 0, y: y, width: bounds.width, height: barHeight)
        trackLayer.cornerRadius = barHeight / 2
        updateUI()
    }
    
    private func updateUI() {
        CATransaction.begin()
        CATransaction.setDisableActions(true)
                
        let trackWidth = bounds.width
        let currentBarHeight = isUserInteracting ? activeBarHeight : barHeight
        // 动态计算 Y 值，确保增厚时依然视觉居中
        let y = (bounds.height - currentBarHeight) / 2
                
        bufferLayer.frame = CGRect(x: 0, y: y, width: trackWidth * CGFloat(buffer), height: currentBarHeight)
        bufferLayer.cornerRadius = currentBarHeight / 2
                
        progressLayer.frame = CGRect(x: 0, y: y, width: trackWidth * CGFloat(progress), height: currentBarHeight)
        progressLayer.cornerRadius = currentBarHeight / 2
                
        let thumbX = trackWidth * CGFloat(progress) - (thumbSize / 2)
        thumbView.frame = CGRect(x: thumbX, y: bounds.midY - (thumbSize / 2), width: thumbSize, height: thumbSize)
                
        CATransaction.commit()
    }
}

extension VideoSlider {
    override func beginTracking(_ touch: UITouch, with event: UIEvent?) -> Bool {
        isUserInteracting = true
        animateState(active: true)
        handleTouch(touch)
        UIImpactFeedbackGenerator(style: .light).impactOccurred()
        return true
    }
        
    override func continueTracking(_ touch: UITouch, with event: UIEvent?) -> Bool {
        handleTouch(touch)
        return true
    }
        
    override func endTracking(_ touch: UITouch?, with event: UIEvent?) {
        isUserInteracting = false
        animateState(active: false)
        sendActions(for: .editingDidEnd)
    }
        
    private func handleTouch(_ touch: UITouch) {
        let location = touch.location(in: self)
        let newValue = max(0, min(1, Float(location.x / bounds.width)))
//        progress = newValue
        // 如果是点击（初次触发），可以加一个极短的线性动画让滑块“吸附”过去
        // 如果是持续拖动，则直接更新，保证手感跟手
        if !isUserInteracting {
            UIView.animate(withDuration: 0.1) {
                self.progress = newValue
                self.layoutIfNeeded()
            }
        } else {
            progress = newValue
        }
        sendActions(for: .valueChanged)
    }
        
    private func animateState(active: Bool) {
        UIView.animate(withDuration: 0.2, delay: 0, options: [.curveEaseOut, .beginFromCurrentState]) {
            self.thumbView.alpha = active ? 1 : 0
            self.thumbView.transform = active ? CGAffineTransform(scaleX: 1.2, y: 1.2) : .identity
            // 触发 layout 以更新 layer 的高度
            self.updateUI()
        }
    }
        
    override func point(inside point: CGPoint, with event: UIEvent?) -> Bool {
        return bounds.insetBy(dx: -20, dy: -20).contains(point)
    }
}

class VideoControl: UIView {
    var seekTo: ((TimeInterval) -> Void)?
        
    private var isUserDragging = false
    private let slider = VideoSlider()
    private let durationLabel = UILabel()
    private let currentTimeLabel = UILabel()
    
    var playbackTime: TimeInterval = 0 {
        didSet { updatePlayback() }
    }
        
    // 中频更新：缓冲可播放到的终点
    var playableTime: TimeInterval = 0 {
        didSet { updatePlayback() }
    }
        
    // 低频更新：总时长
    var duration: TimeInterval = 1 {
        didSet { updatePlayback() }
    }
    
    override init(frame: CGRect) {
        super.init(frame: frame)
        setupUI()
    }
        
    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError() }
    
    private func setupUI() {
        // 配置时间标签样式
        for item in [currentTimeLabel, durationLabel] {
            item.font = .monospacedDigitSystemFont(ofSize: 11, weight: .regular) // 使用等宽数字防止跳动
            item.textColor = .white
            addSubview(item)
            item.translatesAutoresizingMaskIntoConstraints = false
        }
            
        addSubview(slider)
        slider.translatesAutoresizingMaskIntoConstraints = false
            
        // 绑定 Slider 事件
        slider.addTarget(self, action: #selector(sliderValueChanged), for: .valueChanged)
        slider.addTarget(self, action: #selector(sliderTouchEnded), for: [.editingDidEnd, .touchUpInside, .touchUpOutside])
        NSLayoutConstraint.activate([
            // Slider 在上方
            slider.topAnchor.constraint(equalTo: topAnchor),
            slider.leadingAnchor.constraint(equalTo: leadingAnchor),
            slider.trailingAnchor.constraint(equalTo: trailingAnchor),
            slider.heightAnchor.constraint(equalToConstant: 30), // 包含点击热区
                    
            // 时间标签在 Slider 下方
            currentTimeLabel.topAnchor.constraint(equalTo: slider.bottomAnchor, constant: -4),
            currentTimeLabel.leadingAnchor.constraint(equalTo: leadingAnchor),
            currentTimeLabel.bottomAnchor.constraint(equalTo: bottomAnchor),
                    
            durationLabel.topAnchor.constraint(equalTo: slider.bottomAnchor, constant: -4),
            durationLabel.trailingAnchor.constraint(equalTo: trailingAnchor),
            durationLabel.bottomAnchor.constraint(equalTo: bottomAnchor)
        ])
    }
    
    private func updatePlayback() {
        guard !isUserDragging, duration > 0 else { return }
            
        let progress = duration > 0 ? Float(playbackTime / duration) : 0
        let bufferProgress = duration > 0 ? Float(playableTime / duration) : 0
            
        slider.progress = progress
        slider.buffer = bufferProgress
        currentTimeLabel.text = formatTime(playbackTime)
        durationLabel.text = formatTime(duration)
    }
    
    @objc private func sliderValueChanged() {
        isUserDragging = true
        let currentTime = TimeInterval(slider.progress) * duration
        currentTimeLabel.text = formatTime(currentTime)
            
        // 回报给外部，频率由 Slider 的 continueTracking 决定（通常是屏幕刷新率）
//        delegate?.videoControl(self, didUpdateProgress: slider.progress, currentTime: currentTime)
    }
        
    @objc private func sliderTouchEnded() {
        isUserDragging = false
        let seekTime = TimeInterval(slider.progress) * duration
//        delegate?.videoControl(self, didFinishSeekingTo: seekTime)
        seekTo?(seekTime)
    }
    
    private func formatTime(_ time: TimeInterval) -> String {
        let hours = Int(time) / 3600
        let minutes = (Int(time) % 3600) / 60
        let seconds = Int(time) % 60
        if hours > 0 {
            return String(format: "%i:%02i:%02i", hours, minutes, seconds)
        } else {
            return String(format: "%02i:%02i", minutes, seconds)
        }
    }
}
