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

import Kingfisher
import UIKit

final class MediaImageView: UIImageView {
    private var currentMediaID: MediaID?

    override init(frame: CGRect) {
        super.init(frame: frame)
        clipsToBounds = true
        contentMode = .scaleToFill
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    func configure(with media: MediaEntity) {
        // 只有在 id 不相同并且图片没有加载时才需要加载一次
        guard image == nil || media.id != currentMediaID else { return }

        kf.cancelDownloadTask()
        currentMediaID = media.id

        let resource = KF.ImageResource(downloadURL: media.coverURL, cacheKey: "\(media.id)")

        let options: KingfisherOptionsInfo = [
            .transition(.none),
            .cacheOriginalImage,
            .loadDiskFileSynchronously,
            .processingQueue(.dispatch(.global()))
        ]

        if let blurImage = BlurHashCache.shared.object(forKey: media.blurhash as NSString) {
            kf.setImage(with: resource, placeholder: blurImage, options: options)
            return
        }

        image = nil

        // 不在缓存中异步解析 blurhash
        DispatchQueue.global(qos: .userInteractive).async { [weak self] in
            let blurImage = BlurHashCache.placeholder(for: media.blurhash)
            DispatchQueue.main.async {
                guard let self = self, self.currentMediaID == media.id else { return }
                self.kf.setImage(with: resource, placeholder: blurImage, options: options)
            }
        }
    }
}
