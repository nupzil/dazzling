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

import UIKit

protocol LibraryGridManagerActionDelegate: AnyObject {
    func gridManager(_ manager: LibraryGridManager, didSelect id: MediaID, at indexPath: IndexPath)

    func gridManagerDidZoomIn(_ manager: LibraryGridManager)
    func gridManagerDidZoomOut(_ manager: LibraryGridManager)

    func gridManager(_ manager: LibraryGridManager, didRequestPreview id: MediaID, at indexPath: IndexPath)
}

final class LibraryGridManager: NSObject {
    let dataSourceAdapter: LibraryDataSourceAdapter
    private let dataProvider: LibraryCellDataProviding
    private(set) var lastPinchScale: CGFloat = 1.0
    private(set) var collectionView: UICollectionView!
    private weak var delegate: LibraryGridManagerActionDelegate?

    init(dataProvider: LibraryCellDataProviding, delegate: LibraryGridManagerActionDelegate) {
        self.delegate = delegate
        self.dataProvider = dataProvider
        let newLayout = LibraryLayoutFactory.createLayout(columnCount: 1)
        self.collectionView = UICollectionView(frame: .zero, collectionViewLayout: newLayout)
        self.dataSourceAdapter = LibraryDataSourceAdapter(
            collectionView: collectionView,
            dataProvider: dataProvider,
        )
        super.init()
        setupCollectionView()
        collectionView.delegate = self
        collectionView.dataSource = dataSourceAdapter.dataSource
        setupGesture()
    }

    private func setupCollectionView() {
        collectionView.isHidden = true
        collectionView.backgroundColor = .clear
        collectionView.allowsSelection = true
        collectionView.allowsMultipleSelection = false
        collectionView.isUserInteractionEnabled = true
        collectionView.autoresizingMask = [.flexibleWidth, .flexibleHeight]
    }

    private func setupGesture() {
        let pinch = UIPinchGestureRecognizer(target: self, action: #selector(handlePinch(_:)))
        collectionView.addGestureRecognizer(pinch)
    }

    func apply(_ snapshot: NSDiffableDataSourceSnapshot<MediaTimeBucket, MediaID>, animating: Bool = true) {
        dataSourceAdapter.apply(snapshot, animating: animating)
    }

    func reconfigureItems(items: [MediaID]) {
        dataSourceAdapter.reconfigureItems(items)
    }

    func updateLayout(columnCount: Int, animated: Bool = true) {
        collectionView.isHidden = false
        let newLayout = LibraryLayoutFactory.createLayout(columnCount: columnCount)
        collectionView.setCollectionViewLayout(newLayout, animated: animated)
    }
}

extension LibraryGridManager {
    @objc private func handlePinch(_ gesture: UIPinchGestureRecognizer) {
        if gesture.state == .changed {
            if gesture.scale > 1.2 {
                delegate?.gridManagerDidZoomIn(self)
                gesture.scale = 1.0
            } else if gesture.scale < 0.8 {
                delegate?.gridManagerDidZoomOut(self)
                gesture.scale = 1.0
            }
        }
    }
}

extension LibraryGridManager: UICollectionViewDelegate {
    func collectionView(_ collectionView: UICollectionView, didSelectItemAt indexPath: IndexPath) {
        guard let id = dataSourceAdapter.dataSource.itemIdentifier(for: indexPath) else { return }
        delegate?.gridManager(self, didSelect: id, at: indexPath)
    }

    func collectionView(_ collectionView: UICollectionView, contextMenuConfiguration configuration: UIContextMenuConfiguration, highlightPreviewForItemAt indexPath: IndexPath) -> UITargetedPreview? {
        guard let cell = collectionView.cellForItem(at: indexPath) as? LibraryGridCellView else {
            return nil
        }
        let previewView = cell.coverImageView
        let parameters = UIPreviewParameters()
        parameters.backgroundColor = .clear
        return UITargetedPreview(view: previewView, parameters: parameters)
    }

    func collectionView(_ collectionView: UICollectionView, contextMenuConfiguration configuration: UIContextMenuConfiguration, dismissalPreviewForItemAt indexPath: IndexPath) -> UITargetedPreview? {
        guard let cell = collectionView.cellForItem(at: indexPath) as? LibraryGridCellView else {
            return nil
        }
        let parameters = UIPreviewParameters()
        parameters.backgroundColor = .clear
        return UITargetedPreview(view: cell.coverImageView, parameters: parameters)
    }

//    func collectionView(_ collectionView: UICollectionView, contextMenuConfigurationForItemsAt indexPaths: [IndexPath], point: CGPoint) -> UIContextMenuConfiguration? {
//        guard let indexPath = indexPaths.first else { return nil }
//        guard let cell = collectionView.cellForItem(at: indexPath) as? LibraryGridCellView,
//              let currentImage = cell.coverImageView.image
//        else {
//            return nil
//        }
//        return UIContextMenuConfiguration(
//            identifier: indexPath as NSCopying,
//            previewProvider: {
//                ContextMenuPreviewViewController(image: currentImage)
//            }
//        ) { _ in
//            let share = UIAction(title: "分享", image: UIImage(systemName: "square.and.arrow.up")) { _ in }
//            let delete = UIAction(title: "删除", image: UIImage(systemName: "trash"), attributes: .destructive) { _ in }
//            return UIMenu(title: "", children: [share, delete])
//        }
//    }

    func collectionView(_ collectionView: UICollectionView, willPerformPreviewActionForMenuWith configuration: UIContextMenuConfiguration, animator: any UIContextMenuInteractionCommitAnimating) {
        guard let indexPath = configuration.identifier as? IndexPath,
              let id = dataSourceAdapter.dataSource.itemIdentifier(for: indexPath)
        else {
            return
        }
        animator.addCompletion {
            self.delegate?.gridManager(self, didRequestPreview: id, at: indexPath)
        }
    }
}
