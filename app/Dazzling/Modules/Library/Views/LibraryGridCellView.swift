//
//  Created by Nupzil on 2026/3/23.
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

enum BlurHashCache {
    static let shared = NSCache<NSString, UIImage>()

    static func placeholder(for blurhash: String) -> UIImage? {
        if let cached = BlurHashCache.shared.object(forKey: blurhash as NSString) {
            return cached
        }

        let image = UIImage(blurHash: blurhash, size: CGSize(width: 32, height: 32))
        if let image {
            BlurHashCache.shared.setObject(image, forKey: blurhash as NSString)
        }
        return image
    }
}

final class LibraryGridCellView: UICollectionViewCell {
    let durationLabel = UILabel()
    let selectionIcon = UIImageView()
    let coverImageView = MediaClippingView()

    override init(frame: CGRect) {
        super.init(frame: frame)

        isUserInteractionEnabled = true
        contentView.addSubview(coverImageView)
        coverImageView.addSubview(durationLabel)
        coverImageView.addSubview(selectionIcon)

        coverImageView.clipsToBounds = true
        coverImageView.contentMode = .scaleAspectFill
        coverImageView.backgroundColor = .secondarySystemBackground

        durationLabel.textColor = .white
        durationLabel.font = .systemFont(ofSize: 12, weight: .medium)

        selectionIcon.isHidden = true
        selectionIcon.tintColor = .systemBlue
        selectionIcon.contentMode = .scaleAspectFit
        selectionIcon.image = UIImage(systemName: "checkmark.circle.fill")

        durationLabel.translatesAutoresizingMaskIntoConstraints = false
        selectionIcon.translatesAutoresizingMaskIntoConstraints = false
        coverImageView.translatesAutoresizingMaskIntoConstraints = false

        NSLayoutConstraint.activate([
            coverImageView.topAnchor.constraint(equalTo: contentView.topAnchor),
            coverImageView.leadingAnchor.constraint(equalTo: contentView.leadingAnchor),
            coverImageView.trailingAnchor.constraint(equalTo: contentView.trailingAnchor),
            coverImageView.bottomAnchor.constraint(equalTo: contentView.bottomAnchor),

            durationLabel.bottomAnchor.constraint(equalTo: coverImageView.bottomAnchor, constant: -4),
            durationLabel.trailingAnchor.constraint(equalTo: coverImageView.trailingAnchor, constant: -4),

            selectionIcon.trailingAnchor.constraint(equalTo: coverImageView.trailingAnchor, constant: -4),
            selectionIcon.topAnchor.constraint(equalTo: coverImageView.topAnchor, constant: 4),
            selectionIcon.widthAnchor.constraint(equalToConstant: 20),
            selectionIcon.heightAnchor.constraint(equalToConstant: 20)
        ])
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func prepareForReuse() {
        super.prepareForReuse()
        coverImageView.imageView.kf.cancelDownloadTask()
        coverImageView.imageView.image = nil
    }

    func configure(with item: MediaEntity, isSelected: Bool) {
        durationLabel.isHidden = true
        selectionIcon.isHidden = !isSelected
        coverImageView.alpha = isSelected ? 0.85 : 1

        if item.type == .video {
            durationLabel.isHidden = false
            durationLabel.text = formatDuration(item.duration)
        }

        if coverImageView.imageView.image == nil {
            coverImageView.configure(with: item)
        }
    }

    private func placeholder(for blurhash: String) -> UIImage? {
        if let cached = BlurHashCache.shared.object(forKey: blurhash as NSString) {
            return cached
        }

        let image = UIImage(blurHash: blurhash, size: CGSize(width: 32, height: 32))
        if let image {
            BlurHashCache.shared.setObject(image, forKey: blurhash as NSString)
        }
        return image
    }

    private func formatDuration(_ seconds: Double) -> String {
        let total = Int(seconds)
        let h = total / 3600
        let m = (total % 3600) / 60
        let s = total % 60

        if h > 0 {
            return String(format: "%d:%02d:%02d", h, m, s)
        } else {
            return String(format: "%d:%02d", m, s)
        }
    }
}
