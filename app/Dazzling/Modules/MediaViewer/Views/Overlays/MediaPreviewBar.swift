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

import Kingfisher
import UIKit

protocol MediaPreviewBarDelegate: AnyObject {
    func previewBar(_ previewBar: MediaPreviewBar, didSelectItemAt indexPath: IndexPath)
}

final class MediaPreviewBar: UIView, FirstLayoutExecutable {
    private enum Selection {
        case main
    }

    var hasCompletedInitialLayout: Bool = false

    var pendingLayoutCallbacks: [LayoutCallback] = []

    private var currentIndex: Int = 0

    // 预览图的大小 - 根据外部设置的高度来决定, 是正方形
    private var thumbnailSize: CGFloat = 0

    // 预览图之间的间隙,需要根据大图之间的间隙,按比例计算而成
    private var thumbnailSpacing: CGFloat = 0

    // 大图的宽度, 需要根据此属性计算比例
    private var referenceViewportWidth: CGFloat = 0

    weak var delegate: MediaPreviewBarDelegate?

    private var dataProvider: MediaCollectionDataProvider

    private var collectionView: UICollectionView!

    private var diffableDataSource: UICollectionViewDiffableDataSource<Selection, MediaID>!

    init(dataProvider: MediaCollectionDataProvider) {
        self.dataProvider = dataProvider
        super.init(frame: .zero)
        setupCollectionView()
        setupDiffableDataSource(collectionView: collectionView)
        addSubview(collectionView)
        collectionView.snp.makeConstraints { make in
            make.edges.equalToSuperview()
        }
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func layoutSubviews() {
        super.layoutSubviews()
        thumbnailSize = bounds.height
        let inset = (bounds.width - thumbnailSize) / 2
        if collectionView.contentInset.left != inset {
            collectionView.contentInset = UIEdgeInsets(top: 0, left: inset, bottom: 0, right: inset)
        }
        updateLayoutParametersIfNeeded()
        triggerFirstLayoutIfNeeded(isValid: thumbnailSize != 0)
    }

    func apply(_ items: [MediaID], animating: Bool = true) {
        var snapshot = NSDiffableDataSourceSnapshot<Selection, MediaID>()
        snapshot.appendSections([.main])
        snapshot.appendItems(items, toSection: .main)
        diffableDataSource.apply(snapshot, animatingDifferences: animating)
    }

    func scrollToInitialOffset(for id: MediaID) {
        guard let indexPath = self.diffableDataSource.indexPath(for: id),
              indexPath.item < self.collectionView.numberOfItems(inSection: 0)
        else {
            return
        }
        self.collectionView.scrollToItem(at: indexPath, at: .centeredHorizontally, animated: false)
        self.collectionView.layoutIfNeeded()
    }

    func syncCurrentSelectedItem(at indexPath: IndexPath, animated: Bool = true) {
        collectionView.selectItem(at: indexPath, animated: animated, scrollPosition: .centeredHorizontally)
    }

    func syncToReferenceScroll(offsetX: CGFloat) {
        if thumbnailSize == 0 || referenceViewportWidth == 0 {
            return
        }
        let ratio = (thumbnailSize + thumbnailSpacing) / (referenceViewportWidth + MediaViewerLayoutConfig.spaing)
        collectionView.setContentOffset(
            CGPoint(x: offsetX * ratio - collectionView.contentInset.left, y: 0),
            animated: false
        )
    }

    func updateReferenceViewportWidth(_ width: CGFloat) {
        guard width > 0, referenceViewportWidth != width else { return }
        referenceViewportWidth = width
        updateLayoutParametersIfNeeded()
    }

    func cellForItem(at index: Int) -> Cell? {
        guard let cell = collectionView.cellForItem(at: IndexPath(item: index, section: 0)) as? Cell else {
            return nil
        }
        return cell
    }
}

// MARK: - setups

extension MediaPreviewBar {
    private func setupCollectionView() {
        collectionView = UICollectionView(frame: .zero, collectionViewLayout: Layout())
        collectionView.bounces = true
        collectionView.delegate = self
        collectionView.backgroundColor = .clear
        collectionView.decelerationRate = .fast
        collectionView.alwaysBounceHorizontal = false
        collectionView.allowsSelection = true
        collectionView.allowsMultipleSelection = false
        collectionView.showsHorizontalScrollIndicator = false
        collectionView.contentInsetAdjustmentBehavior = .never
    }

    private func setupDiffableDataSource(collectionView: UICollectionView) {
        let cellRegistration = UICollectionView.CellRegistration<Cell, MediaID> { [weak self] cell, _, id in
            guard let self, let item = self.dataProvider.entity(for: id) else { return }
            cell.configure(with: item)
        }
        diffableDataSource = UICollectionViewDiffableDataSource<Selection, MediaID>(collectionView: collectionView) {
            cv, indexPath, id in
            cv.dequeueConfiguredReusableCell(using: cellRegistration, for: indexPath, item: id)
        }
    }

    private func updateLayoutParametersIfNeeded() {
        guard thumbnailSize > 0, referenceViewportWidth > 0 else { return }
        guard let layout = collectionView.collectionViewLayout as? Layout else { return }
        guard !layout.itemSize.equalTo(CGSize(width: thumbnailSize, height: thumbnailSize)) else { return }

        layout.itemSize = CGSize(width: thumbnailSize, height: thumbnailSize)
        thumbnailSpacing = MediaViewerLayoutConfig.spaing * (thumbnailSize / referenceViewportWidth)
        layout.minimumLineSpacing = thumbnailSpacing
        layout.invalidateLayout()
    }
}

// MARK: - UICollectionViewDelegate

extension MediaPreviewBar: UICollectionViewDelegate {
    func scrollViewDidScroll(_ scrollView: UIScrollView) {
        // 只有在用户手动操作预览条时才执行实时计算
        guard scrollView.isDragging || scrollView.isDecelerating else { return }

        let step = thumbnailSize + thumbnailSpacing
        let centerX = collectionView.contentOffset.x + collectionView.bounds.width / 2
        let index = Int(round((centerX / step) - 0.5))

        let safeIndex = max(0, min(index, collectionView.numberOfItems(inSection: 0) - 1))
        if safeIndex != currentIndex {
            currentIndex = safeIndex
            let indexPath = IndexPath(item: safeIndex, section: 0)
            collectionView.selectItem(at: indexPath, animated: false, scrollPosition: [])
            let generator = UISelectionFeedbackGenerator()
            generator.selectionChanged()
            delegate?.previewBar(self, didSelectItemAt: indexPath)
        }
    }

    func collectionView(_ collectionView: UICollectionView, didSelectItemAt indexPath: IndexPath) {
        /// 由外部驱动滚动同步就行, 此次无需进行滚动
        delegate?.previewBar(self, didSelectItemAt: indexPath)
    }
}

// MARK: - UICollectionViewFlowLayout

extension MediaPreviewBar {
    class Layout: UICollectionViewFlowLayout {
        override func prepare() {
            super.prepare()
            scrollDirection = .horizontal
        }

        /// 处理磁吸逻辑：当手指抬起，滚动即将停止时调用
        override func targetContentOffset(forProposedContentOffset proposedContentOffset: CGPoint, withScrollingVelocity velocity: CGPoint) -> CGPoint {
            guard let cv = collectionView else { return proposedContentOffset }

            let viewportWidth = cv.bounds.width
            let step = itemSize.width + minimumLineSpacing

            let centerX = proposedContentOffset.x + viewportWidth / 2
            let approximateIndex = centerX / step

            var targetIndex: CGFloat
            if velocity.x > 0.5 {
                targetIndex = ceil(approximateIndex - 0.5)
            } else if velocity.x < -0.5 {
                targetIndex = floor(approximateIndex - 0.5)
            } else {
                targetIndex = round(approximateIndex - 0.5)
            }

            let targetX = targetIndex * step - (viewportWidth - itemSize.width) / 2

            return CGPoint(x: targetX, y: proposedContentOffset.y)
        }
    }
}

// MARK: - UICollectionViewCell

extension MediaPreviewBar {
    class Cell: UICollectionViewCell {
        private(set) lazy var imageView = MediaImageView(frame: .zero)

        override var isSelected: Bool {
            didSet {
                contentView.layer.borderColor = isSelected ? UIColor.white.cgColor : UIColor.clear.cgColor
                imageView.alpha = isSelected ? 1.0 : 0.7
            }
        }

        override init(frame: CGRect) {
            super.init(frame: frame)
            setupLayout()
        }

        @available(*, unavailable)
        required init?(coder: NSCoder) {
            fatalError("init(coder:) has not been implemented")
        }

        private func setupLayout() {
            contentView.addSubview(imageView)
            imageView.contentMode = .scaleAspectFill
            imageView.snp.makeConstraints { make in
                make.edges.equalToSuperview()
            }

            contentView.layer.cornerRadius = 4
            contentView.layer.borderWidth = 2.0
            contentView.layer.masksToBounds = true
            contentView.layer.borderColor = UIColor.clear.cgColor
        }

        override func prepareForReuse() {
            super.prepareForReuse()
            imageView.image = nil
            imageView.kf.cancelDownloadTask()
        }

        func configure(with item: MediaEntity) {
            imageView.configure(with: item)
        }
    }
}
