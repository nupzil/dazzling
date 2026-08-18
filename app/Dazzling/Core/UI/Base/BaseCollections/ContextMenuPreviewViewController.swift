//
//  Created by Nupzil on 2026/3/25.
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
import SnapKit
import UIKit

extension Int {
    func toMS() -> String {
        let formatter = DateComponentsFormatter()
        formatter.allowedUnits = self >= 3600 ? [.hour, .minute, .second] : [.minute, .second]
        formatter.unitsStyle = .positional
        formatter.zeroFormattingBehavior = .pad
        
        return formatter.string(from: TimeInterval(self)) ?? "00:00"
    }
}

protocol ContextMenuPreviewViewPlayable: AnyObject {
    func play(entity: MediaEntity) -> AVPlayer?
    
    func stop(entity: MediaEntity)
}

class ContextMenuPreviewViewController: UIViewController {
    private let entity: MediaEntity
    weak var playbackProvider: (any MediaPlaybackStateProviding)?
    weak var playerDelegate: ContextMenuPreviewViewPlayable?

    private let stackView = UIStackView()
    private let mediaContainerView = UIView()
    private let imageView = MediaImageView(frame: .zero)
    private let videoView = VideoPreviewView(frame: .zero)
    
    private let loadingIndicator = UIActivityIndicatorView(style: .medium)
    private let progressBar = UIProgressView(progressViewStyle: .default)
    private let timeLabel = UILabel()
    
    private let hashtagView = HashtagFlowView()
    private let descriptionLabel = MarkdownLabelView()
    
    private var cancellables = Set<AnyCancellable>()

    init(entity: MediaEntity) {
        self.entity = entity
        super.init(nibName: nil, bundle: nil)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError("init(coder:) has not been implemented") }

    override func viewDidLoad() {
        super.viewDidLoad()
        
        setupLayout()
        bindPlaybackState()
        configure(with: entity)
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        
        preferredContentSize = view.systemLayoutSizeFitting(
            UIView.layoutFittingCompressedSize
        )
    }
    
    override func viewWillAppear(_ animated: Bool) {
        super.viewWillAppear(animated)
        if entity.type.isVideo {
            if let player = playerDelegate?.play(entity: entity) {
                attach(player)
            }
        }
    }
    
    override func viewDidDisappear(_ animated: Bool) {
        super.viewDidDisappear(animated)
        cancellables.removeAll()
        if entity.type.isVideo {
            playerDelegate?.stop(entity: entity)
            attach(nil)
        }
    }
    
    private func setupLayout() {
        view.backgroundColor = .clear
        view.layer.shadowOpacity = 0.2
        
        stackView.axis = .vertical
        stackView.spacing = 8
        
        view.addSubview(stackView)
        
        mediaContainerView.layer.cornerRadius = 12
        mediaContainerView.clipsToBounds = true
        mediaContainerView.backgroundColor = .black.withAlphaComponent(0.05)
        
        loadingIndicator.hidesWhenStopped = true
        loadingIndicator.color = .white
        
        timeLabel.font = .monospacedDigitSystemFont(ofSize: 10, weight: .regular)
        timeLabel.textColor = .white
        timeLabel.backgroundColor = .black.withAlphaComponent(0.4)
        timeLabel.layer.cornerRadius = 4
        timeLabel.clipsToBounds = true
        
        stackView.snp.makeConstraints { make in
            make.edges.equalToSuperview().inset(10)
        }
        mediaContainerView.snp.makeConstraints { make in
            make.height.equalTo(mediaContainerView.snp.width).multipliedBy(1.0 / entity.aspectRatio)
        }
        
        stackView.addArrangedSubview(mediaContainerView)
        stackView.addArrangedSubview(hashtagView)
        stackView.addArrangedSubview(descriptionLabel)
        
        mediaContainerView.addSubview(imageView)
        mediaContainerView.addSubview(videoView)
        mediaContainerView.addSubview(loadingIndicator)
        mediaContainerView.addSubview(progressBar)
        mediaContainerView.addSubview(timeLabel)
        
        imageView.snp.makeConstraints { $0.edges.equalToSuperview() }
        videoView.snp.makeConstraints { $0.edges.equalToSuperview() }
        loadingIndicator.snp.makeConstraints { $0.center.equalToSuperview() }
        
        progressBar.snp.makeConstraints { make in
            make.leading.trailing.bottom.equalToSuperview()
            make.height.equalTo(2)
        }
                
        timeLabel.snp.makeConstraints { make in
            make.trailing.bottom.equalToSuperview().inset(8)
            make.height.equalTo(16)
        }
    }
    
    private func bindPlaybackState() {
        guard let provider = playbackProvider else { return }
        
        provider.isLoadingPublisher
            .receive(on: DispatchQueue.main)
            .sink { [weak self] loading in
                loading ? self?.loadingIndicator.startAnimating() : self?.loadingIndicator.stopAnimating()
                // 只有不加载时才可能完全显示视频，隐藏封面
                // self?.videoView.isHidden = loading
            }
            .store(in: &cancellables)
        
        Publishers.CombineLatest(provider.currentTimePublisher, provider.durationPublisher)
            .receive(on: DispatchQueue.main)
            .sink { [weak self] current, total in
                guard let self = self, total > 0 else { return }
                let progress = Float(current / total)
                self.progressBar.setProgress(progress, animated: true)
                self.timeLabel.text = self.formatTime(current: current, total: total)
            }
            .store(in: &cancellables)
    }

    private func formatTime(current: TimeInterval, total: TimeInterval) -> String {
        return "\(Int(current).toMS()) / \(Int(total).toMS())"
    }

    private func configure(with entity: MediaEntity) {
        hashtagView.setHashtags(entity.tags.map { $0.name })
        hashtagView.isHidden = entity.tags.isEmpty
        
        descriptionLabel.text = entity.description
        descriptionLabel.isHidden = entity.description.isEmpty
        
        imageView.configure(with: entity)
    }
    
    func attach(_ player: AVPlayer?) {
        videoView.attach(player: player)
        videoView.isHidden = (player == nil)
    }
}
