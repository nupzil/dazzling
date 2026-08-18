//
//  Created by Nupzil on 2026/3/31.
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
import Kingfisher


enum MediaLayout {
    /// 计算容器内 ImageView 尺寸, 由外部容器裁剪, 此处计算的 frame 可能会超出 外部容器的 frame
    static func centerCrop(imageSize: CGSize, viewport: CGRect) -> CGRect {
        guard imageSize.width > 0, imageSize.height > 0 else {
            return viewport
        }

        let imageRatio = imageSize.width / imageSize.height
        let viewportRatio = viewport.width / viewport.height

        var contentSize: CGSize = .zero

        if imageRatio > viewportRatio {
            // 宽图 → 高度贴合
            contentSize.height = viewport.height
            contentSize.width = contentSize.height * imageRatio
        } else {
            // 高图 → 宽度贴合
            contentSize.width = viewport.width
            contentSize.height = contentSize.width / imageRatio
        }

        // ❗ 关键：基于 viewport.center，而不是 (0,0)
        let x = viewport.midX - contentSize.width / 2
        let y = viewport.midY - contentSize.height / 2

        return CGRect(x: x, y: y, width: contentSize.width, height: contentSize.height)
    }

    /// 计算可视区内的 view 的 frame, 影响 height 与上下居中
    static func containerFrame(imageSize: CGSize, containerSize: CGSize, contentInsets: UIEdgeInsets) -> CGRect {
        guard imageSize.width > 0, imageSize.height > 0 else {
            return CGRect(origin: .zero, size: containerSize)
        }

        let imageRatio = imageSize.width / imageSize.height

        // 可用显示区域（最大允许区域）
        let availableHeight = containerSize.height
            - contentInsets.top
            - contentInsets.bottom

        let width = containerSize.width
        let height = min(width / imageRatio, availableHeight)

        let y = contentInsets.top + (availableHeight - height) / 2

        return CGRect(x: 0, y: y, width: width, height: height)
    }
}

/// 使用方需要调用 MediaLayoutEngine.containerFrame 方法计算出 frame 赋值给 MediaClippingView.frame
final class MediaClippingView: UIView {
    let imageView = UIImageView()
    private var imageSize: CGSize = .zero
    private var currentMediaID: MediaID? = nil

    override init(frame: CGRect) {
        super.init(frame: frame)
        setup()
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    private func setup() {
        clipsToBounds = true
        imageView.contentMode = .scaleToFill
        imageView.translatesAutoresizingMaskIntoConstraints = true
        addSubview(imageView)
    }

    override func layoutSubviews() {
        super.layoutSubviews()
        guard imageSize != .zero, bounds != .zero else { return }
        imageView.frame = MediaLayout.centerCrop(imageSize: imageSize, viewport: bounds)
    }

    func setImageSize(_ size: CGSize) {
        imageSize = size
        setNeedsLayout()
    }
    
    func configure(with media: MediaEntity) {
        // 只有在 id 不相同并且图片没有加载时才需要加载一次
        guard imageView.image == nil || media.id != currentMediaID else { return }

        imageView.kf.cancelDownloadTask()
        currentMediaID = media.id
        setImageSize(media.size)

        let resource = KF.ImageResource(downloadURL: media.coverURL, cacheKey: "\(media.id)")

        let options: KingfisherOptionsInfo = [
            .transition(.none),
            .cacheOriginalImage,
            .loadDiskFileSynchronously,
            .processingQueue(.dispatch(.global()))
        ]

        if let blurImage = BlurHashCache.shared.object(forKey: media.blurhash as NSString) {
            imageView.kf.setImage(with: resource, placeholder: blurImage, options: options)
            return
        }

        imageView.image = nil

        // 不在缓存中异步解析 blurhash
        DispatchQueue.global(qos: .userInteractive).async { [weak self] in
            let blurImage = BlurHashCache.placeholder(for: media.blurhash)
            DispatchQueue.main.async {
                guard let self = self, self.currentMediaID == media.id else { return }
                self.imageView.kf.setImage(with: resource, placeholder: blurImage, options: options)
            }
        }
    }
}
