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

protocol LibraryCellDataProviding: AnyObject {
    func media(for id: MediaID) -> MediaEntity?
    func isSelected(_ id: MediaID) -> Bool
    func timeBucket(at index: Int) -> MediaTimeBucket?
}

class LibraryDataSourceAdapter {
    private weak var dataProvider: LibraryCellDataProviding?
    var dataSource: UICollectionViewDiffableDataSource<MediaTimeBucket, MediaID>!

    init(collectionView: UICollectionView, dataProvider: LibraryCellDataProviding) {
        self.dataProvider = dataProvider
        configureDataSource(collectionView)
    }

    private func configureDataSource(_ collectionView: UICollectionView) {
        let cellRegistration = UICollectionView.CellRegistration<LibraryGridCellView, MediaID> { [weak self] cell, _, id in
            guard let item = self?.dataProvider?.media(for: id) else { return }
            cell.configure(with: item, isSelected: self!.dataProvider!.isSelected(id))
        }

        let headerRegistration = UICollectionView.SupplementaryRegistration<LibrarySectionHeaderView>(
            elementKind: UICollectionView.elementKindSectionHeader
        ) { [weak self] header, _, indexPath in
            guard let section = self?.dataProvider?.timeBucket(at: indexPath.section) else { return }

            header.dateLabel.text = "\(section.dateStr)"
            header.countLabel.text = "\(section.count)项"
        }

        dataSource = UICollectionViewDiffableDataSource<MediaTimeBucket, MediaID>(collectionView: collectionView) { cv, indexPath, id in
            cv.dequeueConfiguredReusableCell(using: cellRegistration, for: indexPath, item: id)
        }

        dataSource.supplementaryViewProvider = { cv, _, indexPath in
            cv.dequeueConfiguredReusableSupplementary(using: headerRegistration, for: indexPath)
        }
    }
    
    func reconfigureItems(_ ids: [MediaID]) {
        var snapshot = dataSource.snapshot()
        snapshot.reconfigureItems(ids)
        dataSource.apply(snapshot, animatingDifferences: false)
    }

    func apply(_ snapshot: NSDiffableDataSourceSnapshot<MediaTimeBucket, MediaID>, animating: Bool = true) {
        dataSource.apply(snapshot, animatingDifferences: animating)
    }
}
