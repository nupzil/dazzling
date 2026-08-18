//
//  Created by Nupzil on 2026/4/2.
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

class CollectionDataSourceAdapter {
    enum CellType {
        case GridCell
        case WaterfallCell
    }

    typealias DataSource = UICollectionViewDiffableDataSource<MediaSection, MediaID>

    private(set) var dataSource: DataSource!
    private let dataProvider: MediaEntityProvider

    init(dataProvider: MediaEntityProvider) {
        self.dataProvider = dataProvider
    }

    func setup(collectionView: UICollectionView, cellType: CellType) {
        let mediaCellReg = UICollectionView.CellRegistration<SquareGridCellView, MediaID> { [weak self] cell, _, mediaID in
            guard let self, let mediaEntity = self.dataProvider.entity(for: mediaID) else { return }
            cell.isMarked = self.dataProvider.isSelected(mediaID)
            if cell.representedIdentifier != mediaID {
                cell.representedIdentifier = mediaID
                cell.configure(with: mediaEntity)
            }
        }
        dataSource = DataSource(collectionView: collectionView) { collectionView, indexPath, item in
            switch cellType {
            case .GridCell:
                return collectionView.dequeueConfiguredReusableCell(using: mediaCellReg, for: indexPath, item: item)
            case .WaterfallCell:
                return nil
            }
        }
    }

    func apply(_ sections: [MediaGalleryState.Section], animating: Bool = true) {
        var snapshot = NSDiffableDataSourceSnapshot<MediaSection, MediaID>()

        snapshot.appendSections(sections.map { $0.category })

        for model in sections {
            snapshot.appendItems(model.items, toSection: model.category)
        }

        dataSource.apply(snapshot, animatingDifferences: animating)
    }

    func reconfigure(items: [MediaID]) {
        var snapshot = dataSource.snapshot()
        snapshot.reconfigureItems(items)
        dataSource.apply(snapshot, animatingDifferences: false)
    }

    func itemIdentifier(at indexPath: IndexPath) -> MediaID? {
        return dataSource.itemIdentifier(for: indexPath)
    }

    func indexOfSection(section: MediaSection) -> Int? {
        return dataSource.snapshot().indexOfSection(section)
    }

    func itemIdentifier(for indexPath: IndexPath) -> MediaEntity? {
        guard let mediaId = dataSource.itemIdentifier(for: indexPath) else { return nil }

        return dataProvider.entity(for: mediaId)
    }
}
