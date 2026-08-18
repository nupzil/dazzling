//
//  Created by Nupzil on 2026/3/26.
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
import UIKit

final class MediaBottomToolbar: UIView {
    static var preferredHeight: CGFloat { 44 }

    enum Action {
        case trash, forward, backward, toggleFavorite, togglePlayPause, toggleOrientation
    }

    var onAction: ((Action) -> Void)?

    var isPlaying: Bool = false {
        didSet {
            let imageName = isPlaying ? "pause.fill" : "play.fill"
            playPauseButton.configuration?.image = UIImage(systemName: imageName)
        }
    }

    var mediaKind: MediaKind = .image {
        didSet {
            videoControls.isHidden = !mediaKind.isVideo
        }
    }

    private var videoControls: UIStackView!

    private lazy var likeButton = IconButton("heart")

    private lazy var deleteButton = IconButton("trash")

    private lazy var playPauseButton = IconButton("play.fill")

    private lazy var forwardButton = IconButton("15.arrow.trianglehead.clockwise")

    private lazy var backwardButton = IconButton("15.arrow.trianglehead.counterclockwise")

    override init(frame: CGRect) {
        super.init(frame: frame)
        setupLayout()
        setupActions()
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    private func setupLayout() {
        clipsToBounds = true

        videoControls = UIStackView.make(
            axis: .horizontal,
            spacing: 8,
            alignment: .center,
        )
        videoControls.addArrangedSubviews([backwardButton, playPauseButton, forwardButton])

        let mainStack = UIStackView.make(
            axis: .horizontal,
            alignment: .center,
            distribution: .equalSpacing,
        )
        mainStack.addArrangedSubviews([likeButton, videoControls, deleteButton])

        addSubview(mainStack)
        mainStack.snp.makeConstraints { make in
            make.edges.equalToSuperview()
            make.height.equalTo(Self.preferredHeight)
        }

        videoControls.snp.makeConstraints { make in
            make.height.centerX.equalToSuperview()
        }

        for item in [likeButton, deleteButton, backwardButton, forwardButton] {
            item.snp.makeConstraints { $0.width.height.equalTo(44) }
        }
    }

    private func setupActions() {
        likeButton.action = { [weak self] in self?.onAction?(.toggleFavorite) }
        deleteButton.action = { [weak self] in self?.onAction?(.trash) }
        playPauseButton.action = { [weak self] in self?.onAction?(.togglePlayPause) }
        forwardButton.action = { [weak self] in self?.onAction?(.forward) }
        backwardButton.action = { [weak self] in self?.onAction?(.backward) }
    }
}

extension MediaBottomToolbar {
    private class IconButton: UIButton {
        var action: (() -> Void)?

        init(_ systemName: String) {
            super.init(frame: .zero)
            setup(systemName)
        }

        private func setup(_ systemName: String) {
            var config = UIButton.Configuration.plain()
            config.image = UIImage(systemName: systemName)
            config.preferredSymbolConfigurationForImage = .init(pointSize: 20, weight: .unspecified)
            config.baseForegroundColor = .white
            configuration = config
            addAction(UIAction { [weak self] _ in self?.action?() }, for: .primaryActionTriggered)
        }

        override var isHighlighted: Bool {
            didSet {
                UIView.animate(withDuration: 0.1) {
                    self.transform = self.isHighlighted ? CGAffineTransform(scaleX: 0.9, y: 0.9) : .identity
                }
            }
        }

        @available(*, unavailable)
        required init?(coder: NSCoder) {
            fatalError("init(coder:) has not been implemented")
        }
    }
}
