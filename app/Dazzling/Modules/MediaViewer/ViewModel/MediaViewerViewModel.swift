//
//  Created by Nupzil on 2026/3/5.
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

import Combine
import SwiftUI
import UIKit

protocol MediaViewerViewModelDelegate: AnyObject {
    func goBack(_ viewModel: MediaViewerViewModel)
}

/// 全部操作都代理到 vm 上，否则后续调整非常麻烦
final class MediaViewerViewModel: ObservableObject {
    let dataSource: MediaDataSource
    weak var coordinatorDelegate: MediaViewerViewModelDelegate?

    enum EventSource {
        case previewBar, collectionView
    }

    struct CurrentMedia: Equatable {
        let currentIndex: Int
        let currentMediaId: MediaID
        let source: EventSource
        let item: MediaEntity
    }

    @Published var currentItem: CurrentMedia?

    init(dataSource: MediaDataSource) {
        self.dataSource = dataSource
        self.currentItem = .init(
            currentIndex: dataSource.currentScrollingIndex,
            currentMediaId: dataSource.allIDs[dataSource.currentScrollingIndex],
            source: .collectionView,
            item: dataSource.current()!
        )
    }

    func dismiss() {
        coordinatorDelegate?.goBack(self)
    }

    func updateCurrentMedia(at index: Int, source: EventSource) {
        dataSource.updateCurrentIndex(index)
        currentItem = .init(
            currentIndex: index,
            currentMediaId: dataSource.allIDs[index],
            source: source,
            item: dataSource.current()!
        )
    }

    func entity(at index: Int) -> MediaEntity? {
        dataSource.item(at: index, preload: true)
    }

    func entity(for mediaId: MediaID) -> MediaEntity? {
        dataSource.item(for: mediaId, preload: true)
    }
}
