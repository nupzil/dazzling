//
//  Created by Nupzil on 2026/3/24.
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

import SnapKit
import SwiftUI
import UIKit

enum OverlayAction {
    case back
    case tooglePip
    case share
    case saveToAlbum
    case addToGroup
    case addTag
    case setPlaybackSpeed(Double)
    case tapTag(String)
    case seek(to: TimeInterval)
    case toggleFavorite
    case delete
    case togglePlayPause
    case step(seconds: TimeInterval)
    case toggleOrientation
}

protocol MediaOverlayDelegate: AnyObject {
    func mediaOverlay(_ view: MediaOverlayView, didTrigger action: OverlayAction)
}

final class MediaOverlayView: UIView {
    weak var delegate: MediaOverlayDelegate?

    private let previewBar: MediaPreviewBar
    private let videoControl = VideoControl()
    private let hashtagView = HashtagFlowView()
    private let navigationBar = MediaNavigationBar()
    private let bottomToolbar = MediaBottomToolbar()
    private let descriptionLabel = MarkdownLabelView()

    private let safeAreaSpacer = UIView()
    private let bottomContainer = UIView()
    let bottomStack = UIStackView()

    var title: String = "0/0" {
        didSet {
            navigationBar.setTitle(title)
        }
    }

    var mediaDescription: String = "" {
        didSet {
            descriptionLabel.text = mediaDescription
            descriptionLabel.isHidden = mediaDescription.isEmpty
        }
    }

    var isPlaying: Bool = false {
        didSet {
            bottomToolbar.isPlaying = isPlaying
        }
    }

    var pipStatus: PipStatus = .inactive {
        didSet {
            navigationBar.isPipActive = (pipStatus == .active)
        }
    }

    var playbackTime: TimeInterval = 0 {
        didSet {
            videoControl.playbackTime = playbackTime
        }
    }

    var playableTime: TimeInterval = 0 {
        didSet {
            videoControl.playableTime = playableTime
        }
    }

    var duration: Double = 0 {
        didSet {
            videoControl.duration = duration
            /// todo Toolbar 也需要这个信息
        }
    }

    var mediaKind: MediaKind = .image {
        didSet {
            bottomToolbar.mediaKind = mediaKind
            videoControl.isHidden = !mediaKind.isVideo
            navigationBar.isPipSupported = mediaKind.isVideo
        }
    }

    var hashtags: [String] = [] {
        didSet {
            hashtagView.setHashtags(hashtags)
            hashtagView.isHidden = hashtags.isEmpty
        }
    }

    var contentInsets: UIEdgeInsets {
        let top = UIWindow.safeArea.top + MediaNavigationBar.preferredHeight
        let bottom = UIWindow.safeArea.bottom + MediaBottomToolbar.preferredHeight
        return UIEdgeInsets(top: top, left: 0, bottom: bottom, right: 0)
    }

    init(previewBar: MediaPreviewBar) {
        self.previewBar = previewBar
        super.init(frame: .zero)
        setupUI()
        setupActionRoutes()
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError() }

    override func hitTest(_ point: CGPoint, with event: UIEvent?) -> UIView? {
        let hitView = super.hitTest(point, with: event)
        if hitView == self {
            return nil
        }
        return hitView
    }

    func configure(media: MediaEntity) {
        mediaKind = media.type
        duration = media.duration
        mediaDescription = media.description
        hashtags = media.tags.map { $0.name }
    }

    private func notify(_ action: OverlayAction) {
        delegate?.mediaOverlay(self, didTrigger: action)
    }

    private func setupUI() {
        let navBackgroundView = UIView()
        navBackgroundView.backgroundColor = UIColor.black.withAlphaComponent(0.5)
        addSubview(navBackgroundView)

        navBackgroundView.snp.makeConstraints { make in
            make.top.leading.trailing.equalToSuperview()
            make.height.equalTo(UIWindow.safeArea.top + MediaNavigationBar.preferredHeight)
        }
        
        addSubview(navigationBar)
        navigationBar.snp.makeConstraints { make in
            make.leading.trailing.equalToSuperview()
            make.top.equalToSuperview().offset(UIWindow.safeArea.top)
            make.height.equalTo(MediaNavigationBar.preferredHeight)
        }


        addSubview(bottomContainer)
        bottomContainer.snp.makeConstraints { $0.leading.trailing.bottom.equalToSuperview() }

        bottomStack.spacing = 8
        bottomStack.axis = .vertical
        bottomStack.alignment = .fill
        bottomStack.distribution = .fill
        bottomStack.isLayoutMarginsRelativeArrangement = true
        bottomStack.layoutMargins = UIEdgeInsets(top: 12, left: 16, bottom: 0, right: 16)

        bottomContainer.addSubview(bottomStack)
        bottomStack.snp.makeConstraints { $0.top.leading.trailing.equalToSuperview() }
        bottomContainer.addSubview(bottomToolbar)
        bottomToolbar.snp.makeConstraints {
            $0.top.equalTo(bottomStack.snp.bottom)
            $0.leading.trailing.equalToSuperview()
            $0.height.equalTo(MediaBottomToolbar.preferredHeight)
        }
        /// 如果外面使用了 iOS 18 的 zoom 转场（很有可能与隐藏 tabbar 有关）
        /// 将会影响 make.bottom.equalTo(self.safeAreaLayoutGuide.snp.bottom) 的约束，并且没有还原回去
        /// 所以此处暂时使用 UIWindow.safeArea 来填充一个 UIview 来作为安全边距
        /// 需要注意 bottomStack 不能有间距哦，否则需要考虑两个元素中间的间隙
        bottomContainer.addSubview(safeAreaSpacer)
        safeAreaSpacer.snp.makeConstraints { make in
            make.top.equalTo(bottomToolbar.snp.bottom)
            make.leading.trailing.bottom.equalToSuperview()
            make.height.equalTo(UIWindow.safeArea.bottom)
        }

        bottomContainer.backgroundColor = UIColor.black.withAlphaComponent(0.5)

        descriptionLabel.font = .systemFont(ofSize: 13, weight: .regular)
        descriptionLabel.lineSpacing = 6
        descriptionLabel.letterSpacing = 0.5
        descriptionLabel.textColor = .white

        for item in [hashtagView, descriptionLabel, videoControl, previewBar] {
            bottomStack.addArrangedSubview(item)
        }

       
        videoControl.snp.makeConstraints { $0.height.equalTo(44) }
        previewBar.snp.makeConstraints { $0.height.equalTo(60) }
    }

    private func setupActionRoutes() {
        navigationBar.onAction = { [weak self] navAction in
            switch navAction {
            case .back:
                self?.notify(.back)
            case .share:
                self?.notify(.share)
            case .save:
                self?.notify(.saveToAlbum)
            case .addTag:
                self?.notify(.addTag)
            case .togglePip:
                self?.notify(.tooglePip)
            case .addToGroup:
                self?.notify(.addToGroup)
            }
        }
        
        videoControl.seekTo = {[weak self] to in
            self?.notify(.seek(to: to))
        }

        bottomToolbar.onAction = { [weak self] tbAction in
            switch tbAction {
            case .trash:
                self?.notify(.delete)
            case .forward:
                self?.notify(.step(seconds: 15))
            case .backward:
                self?.notify(.step(seconds: -15))
            case .toggleFavorite:
                self?.notify(.toggleFavorite)
            case .togglePlayPause:
                self?.notify(.togglePlayPause)
            case .toggleOrientation:
                self?.notify(.toggleOrientation)
            }
        }
        
        

        // 3. 业务 Actions
        hashtagView.onHashtagTap = { [weak self] tag in self?.notify(.tapTag(tag)) }
    }

    func setOverlay(hidden: Bool, animated: Bool) {
        let topTransform = hidden ? CGAffineTransform(translationX: 0, y: -navigationBar.frame.height - safeAreaInsets.top) : .identity
        let bottomTransform = hidden ? CGAffineTransform(translationX: 0, y: bottomContainer.frame.height + safeAreaInsets.bottom) : .identity
        let targetAlpha: CGFloat = hidden ? 0 : 1

        guard animated else {
            navigationBar.transform = topTransform
            bottomContainer.transform = bottomTransform
            navigationBar.alpha = targetAlpha
            bottomContainer.alpha = targetAlpha
            return
        }

        UIView.animate(
            withDuration: 0.3,
            delay: 0,
            options: [.curveEaseOut, .beginFromCurrentState],
            animations: {
                self.navigationBar.transform = topTransform
                self.bottomContainer.transform = bottomTransform
                self.navigationBar.alpha = targetAlpha
                self.bottomContainer.alpha = targetAlpha
            },
            completion: nil
        )
    }
}
