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

import AVFoundation
import Kingfisher
import UIKit

extension MediaCollectionManager {
    class MediaCollectionCell: UICollectionViewCell {
        private let zoomContainer = ZoomContainerView()
        private var mediaContainer = MediaContainerView()

        var imageView: MediaClippingView {
            mediaContainer.imageView
        }

        var isReadyForPopTransition: Bool {
            guard bounds.size != .zero, zoomContainer.contentSize != .zero else {
                return false
            }
            // 如果图片高度小于屏幕高度就允许执行 pop 转场
            return zoomContainer.contentSize.height < bounds.height
        }

        override init(frame: CGRect) {
            super.init(frame: frame)
            setupLayout()
        }

        private func setupLayout() {
            contentView.addSubview(zoomContainer)
            zoomContainer.snp.makeConstraints { make in
                make.edges.equalToSuperview()
            }
            // 禁止 UIScrollView 自动调整 contentInset
            zoomContainer.contentInsetAdjustmentBehavior = .never
            zoomContainer.configure(with: mediaContainer, intrinsicSize: .zero)
        }

        @available(*, unavailable)
        required init?(coder: NSCoder) {
            fatalError("init(coder:) has not been implemented")
        }

        override func prepareForReuse() {
            super.prepareForReuse()
            resetZoom()
            mediaContainer.prepareForReuse()
        }

        func configure(with item: MediaEntity) {
            resetZoom()
            mediaContainer.configure(with: item)
            zoomContainer.setContentSize(item.size)
        }

        func updateLayout(viewportInsets: UIEdgeInsets) {
            zoomContainer.viewportInsets = viewportInsets
        }

        func resetZoom() {
            zoomContainer.contentOffset = .zero
            zoomContainer.setZoomScale(1.0, animated: false)
        }

        func attach(player: AVPlayer?) {
            mediaContainer.attach(player: player)
        }
        
        // 只有没有垂直都能触发 pop 交互式转场
        func canBeginInteractivePopTransition() -> Bool {
            return zoomContainer.contentOffset.y <= 0
        }
        
        var currentImageViewHeight: CGFloat? {
            zoomContainer.contentSize.height
        }
    }
}
