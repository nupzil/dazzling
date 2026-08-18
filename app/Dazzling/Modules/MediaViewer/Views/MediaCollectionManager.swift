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
import UIKit

enum MediaViewerLayoutConfig {
    static let spaing: CGFloat = 40
}

protocol MediaCollectionDataProvider: AnyObject {
    var totalCount: Int { get }
    func entity(at index: Int) -> MediaEntity?
    func entity(for id: MediaID) -> MediaEntity?
}

protocol MediaCollectionDelegate: AnyObject {
    func mediaManagerDidTap(_ manager: MediaCollectionManager)
    func mediaManager(_ manager: MediaCollectionManager, didScrollTo index: Int)
    func mediaManager(_ manager: MediaCollectionManager, didScrollOffsetX offsetX: CGFloat)
}

final class MediaCollectionManager: NSObject {
    private enum Section {
        case main
    }

    class CollectionView: UICollectionView, FirstLayoutExecutable {
        var hasCompletedInitialLayout: Bool = false

        var pendingLayoutCallbacks: [LayoutCallback] = []

        override func layoutSubviews() {
            super.layoutSubviews()
            triggerFirstLayoutIfNeeded(isValid: bounds.width > 0)
        }
    }

    weak var delegate: MediaCollectionDelegate?
    private(set) var collectionView: CollectionView!
    private let dataProvider: MediaCollectionDataProvider
    private let preferencesManager: AppPreferencesManager
    private var diffableDataSource: UICollectionViewDiffableDataSource<Section, MediaID>!

    private var currentIndex: Int = 0
    private var currentOverlayInsets: UIEdgeInsets = .zero

    init(dataProvider: MediaCollectionDataProvider, preferencesManager: AppPreferencesManager) {
        self.dataProvider = dataProvider
        self.preferencesManager = preferencesManager
        super.init()
        setupCollectionView()
        setupDiffableDataSource(collectionView: collectionView)
        setupGestureRecognizers()
    }

    func apply(_ items: [MediaID], animating: Bool = true) {
        var snapshot = NSDiffableDataSourceSnapshot<Section, MediaID>()
        snapshot.appendSections([.main])
        snapshot.appendItems(items, toSection: .main)
        diffableDataSource.apply(snapshot, animatingDifferences: animating)
    }

    func cellForItem(for id: MediaID) -> MediaCollectionCell? {
        guard let indexPath = diffableDataSource.indexPath(for: id) else {
            return nil
        }
        guard let cell = collectionView.cellForItem(at: indexPath) as? MediaCollectionCell else {
            return nil
        }
        return cell
    }

    func cellForItem(at index: Int) -> MediaCollectionCell? {
        let indexPath = IndexPath(item: index, section: 0)
        guard let cell = collectionView.cellForItem(at: indexPath) as? MediaCollectionCell else {
            return nil
        }
        return cell
    }

    func updateLayout(size: CGSize) {
//        if let layout = collectionView.collectionViewLayout as? UICollectionViewCompositionalLayout, layout.itemSize != size {
//            layout.itemSize = size
//            layout.invalidateLayout()
//        }
    }

    func scrollToInitialOffset(for id: MediaID) {
        guard let indexPath = diffableDataSource.indexPath(for: id),
              indexPath.item < collectionView.numberOfItems(inSection: 0)
        else {
            return
        }
        collectionView.scrollToItem(at: indexPath, at: .centeredHorizontally, animated: false)
        collectionView.layoutIfNeeded()
    }

    func updateContentInsets(_ insets: UIEdgeInsets) {
        guard currentOverlayInsets != insets else { return }
        currentOverlayInsets = insets
        for cell in collectionView.visibleCells {
            if let mediaCell = cell as? MediaCollectionCell {
                mediaCell.updateLayout(viewportInsets: insets)
            }
        }
    }

    func scrollTo(at indexPath: IndexPath) {
        collectionView.scrollToItem(at: indexPath, at: .centeredHorizontally, animated: true)
    }

    func attachPlayer(_ player: AVPlayer?, to index: Int) {
        let indexPath = IndexPath(item: index, section: 0)
        guard let cell = collectionView.cellForItem(at: indexPath) as? MediaCollectionCell else { return }
        cell.attach(player: player)
    }

    func isCellVisible(at index: Int, threshold: CGFloat = 0.6) -> Bool {
        guard let collectionView = collectionView,
              let cell = collectionView.cellForItem(at: IndexPath(item: index, section: 0))
        else {
            return false
        }
        let cellFrameInSuperview = collectionView.convert(cell.frame, to: collectionView.superview)
        let visibleFrame = collectionView.superview?.bounds ?? .zero

        let intersection = cellFrameInSuperview.intersection(visibleFrame)

        let visibleArea = intersection.width * intersection.height
        let totalArea = cellFrameInSuperview.width * cellFrameInSuperview.height

        guard totalArea > 0 else { return false }

        let ratio = visibleArea / totalArea

        return ratio >= threshold
    }
}

extension MediaCollectionManager {
    private func makeLayout() -> UICollectionViewLayout {
        UICollectionViewCompositionalLayout { _, _ in
            let item = NSCollectionLayoutItem(
                layoutSize: NSCollectionLayoutSize(
                    widthDimension: .fractionalWidth(1.0),
                    heightDimension: .fractionalHeight(1.0)
                )
            )
            let group = NSCollectionLayoutGroup.horizontal(
                layoutSize: NSCollectionLayoutSize(
                    widthDimension: .fractionalWidth(1.0),
                    heightDimension: .fractionalHeight(1.0)
                ),
                subitems: [item]
            )
            let section = NSCollectionLayoutSection(group: group)
            section.contentInsets = .zero
            section.interGroupSpacing = MediaViewerLayoutConfig.spaing
            section.orthogonalScrollingBehavior = .groupPagingCentered

            /// 此处处理 offsetX 同步与 currentIndex 逻辑, 这里不用考虑到到底会不会真正执行
            /// 因为会被上层代理, Controller 就是干这个的
            section.visibleItemsInvalidationHandler = { [weak self] items, offset, env in
                guard let self = self else { return }

                self.delegate?.mediaManager(self, didScrollOffsetX: offset.x)

                let centerX = offset.x + env.container.contentSize.width / 2
                guard let closest = items.min(by: { abs($0.center.x - centerX) < abs($1.center.x - centerX) }) else {
                    return
                }

                if self.currentIndex != closest.indexPath.item {
                    self.currentIndex = closest.indexPath.item
                    delegate?.mediaManager(self, didScrollTo: self.currentIndex)
                }
            }
            return section
        }
    }

    private func setupCollectionView() {
        collectionView = CollectionView(frame: .zero, collectionViewLayout: makeLayout())
        collectionView.bounces = true
        collectionView.delegate = self
        collectionView.backgroundColor = .clear
        collectionView.decelerationRate = .fast
        collectionView.alwaysBounceHorizontal = false
        collectionView.showsHorizontalScrollIndicator = false
        collectionView.contentInsetAdjustmentBehavior = .never
    }

    private func setupDiffableDataSource(collectionView: UICollectionView) {
        let cellRegistration = UICollectionView.CellRegistration<MediaCollectionCell, MediaID> { [weak self] cell, _, id in
            guard let self, let item = self.dataProvider.entity(for: id) else { return }
            cell.configure(with: item)
            cell.updateLayout(viewportInsets: self.currentOverlayInsets)
        }
        diffableDataSource = UICollectionViewDiffableDataSource<Section, MediaID>(collectionView: collectionView) {
            cv, indexPath, id in
            cv.dequeueConfiguredReusableCell(using: cellRegistration, for: indexPath, item: id)
        }
    }

    private func setupGestureRecognizers() {
        let singleTap = UITapGestureRecognizer { [weak self] _ in
            guard let self else { return }
            self.delegate?.mediaManagerDidTap(self)
        }
        singleTap.delegate = self
        singleTap.numberOfTapsRequired = 1
        collectionView.addGestureRecognizer(singleTap)
    }
}

extension MediaCollectionManager: UICollectionViewDelegate {
    func collectionView(_ collectionView: UICollectionView, didEndDisplaying cell: UICollectionViewCell, forItemAt indexPath: IndexPath) {
        if let cell = cell as? MediaCollectionCell {
            cell.resetZoom()
            cell.attach(player: nil)
        }
    }
}

extension MediaCollectionManager: UIGestureRecognizerDelegate {
    func gestureRecognizer(_ gestureRecognizer: UIGestureRecognizer, shouldReceive touch: UITouch) -> Bool {
        guard let view = touch.view else { return true }
        if view is UIControl {
            return false
        }
        return true
    }
}
