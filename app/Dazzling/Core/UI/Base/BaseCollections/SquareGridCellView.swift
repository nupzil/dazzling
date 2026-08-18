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

final class SquareGridCellView: UICollectionViewCell {
    var representedIdentifier: MediaID?
    var isMarked: Bool = false {
        didSet {
            if oldValue != isMarked {
                setNeedsUpdateConfiguration()
            }
        }
    }

    let durationLabel = UILabel()
    let selectBadgeView = SelectCheckmarkView()
    let coverImageView = MediaImageView(frame: .zero)
    let likeIcon = UIImageView()

    override init(frame: CGRect) {
        super.init(frame: frame)

        isUserInteractionEnabled = true
        contentView.addSubview(coverImageView)
        coverImageView.addSubview(likeIcon)
        coverImageView.addSubview(durationLabel)
        coverImageView.addSubview(selectBadgeView)
        coverImageView.clipsToBounds = true
        coverImageView.contentMode = .scaleAspectFill

        durationLabel.textColor = .white
        durationLabel.font = .systemFont(ofSize: 12, weight: .medium)

        likeIcon.isHidden = true
        durationLabel.isHidden = true
        selectBadgeView.isHidden = true

        likeIcon.image = UIImage(systemName: "heart.fill")
        likeIcon.tintColor = .systemRed
        likeIcon.contentMode = .scaleAspectFit

        likeIcon.snp.makeConstraints { make in
            make.leading.equalToSuperview().offset(4)
            make.bottom.equalToSuperview().offset(-4)
        }

        coverImageView.snp.makeConstraints { make in
            make.edges.equalToSuperview()
        }

        durationLabel.snp.makeConstraints { make in
            make.bottom.equalToSuperview().offset(-4)
            make.trailing.equalToSuperview().offset(-4)
        }

        selectBadgeView.snp.makeConstraints { make in
            make.width.height.equalTo(20)
            make.top.equalToSuperview().offset(4)
            make.trailing.equalToSuperview().offset(-4)
        }
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func prepareForReuse() {
        super.prepareForReuse()
        isMarked = false
        representedIdentifier = nil
        coverImageView.kf.cancelDownloadTask()
        coverImageView.image = nil
    }

    override func updateConfiguration(using state: UICellConfigurationState) {
        super.updateConfiguration(using: state)

        selectBadgeView.isHidden = !isMarked
        selectBadgeView.isSelected = isMarked
        coverImageView.alpha = isMarked ? 0.85 : 1
    }

    func configure(with item: MediaEntity) {
        durationLabel.isHidden = true
        selectBadgeView.isHidden = true
        likeIcon.isHidden = !item.isFavorite

        if item.type.isVideo {
            durationLabel.isHidden = false
            durationLabel.text = formatDuration(item.duration)
        }

        if coverImageView.image == nil {
            coverImageView.configure(with: item)
        }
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

extension SquareGridCellView: MediaPreviewContextMenuProviding {
    var previewSourceView: UIImageView {
        coverImageView
    }
}
