//
//  Created by Nupzil on 2026/3/4.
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
import Foundation
import SwiftUI

enum DataError: LocalizedError {
    case deallocated
    case custom(String)
    case loadFailed(String)

    var errorDescription: String? {
        switch self {
        case .loadFailed(let reason): return "加载失败: \(reason)"
        case .deallocated: return "请求已取消"
        case .custom(let message): return message
        }
    }
}

protocol LibraryViewModelDelegate: AnyObject {
    func onNavigateToMediaDetail(_ viewModel: LibraryViewModel, dataSource: MediaDataSource)
}

final class LibraryViewModel: ObservableObject {
    weak var coordinator: LibraryViewModelDelegate?

    let selectionManager = SelectionManager<MediaID>()
    let navState = LibraryNavigationStateModel()
    let dataProvider: LibraryDataProvider
    private var cancellables = Set<AnyCancellable>()

    @Published var keyword: String = ""
    @Published var mediaKinds: MediaKind = .all
    @Published private(set) var columnCount: Int = 3
    @Published private(set) var sections: [MediaTimeBucket] = []
    @Published private(set) var snapshot: NSDiffableDataSourceSnapshot<MediaTimeBucket, MediaID> = .init()

    private var refreshTask: Task<Void, Never>?


    init(dataProvider: LibraryDataProvider) {
        self.dataProvider = dataProvider
        self.bind()
    }

    private func bind() {
        self.dataProvider.$sections
            .combineLatest(self.dataProvider.dataSource.$allIDs)
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self = self else { return }
                self.snapshot = LibrarySnapshotBuilder.build(
                    sections: self.dataProvider.sections,
                    allIds: self.dataProvider.dataSource.allIDs,
                    items: self.dataProvider.dataSource.items,
                )
            }
            .store(in: &self.cancellables)

        self.dataProvider.dataSource.$total
            .receive(on: DispatchQueue.main)
            .sink { [weak self] total in
                guard let self = self else { return }
                let txt = NumberFormatter.localizedString(
                    from: NSNumber(value: total),
                    number: .decimal
                )
                self.navState.subtitle = "\(txt) Items"
                if total == 0 {
                    self.navState.rightBarButtonType = .hidden
                } else {
                    self.navState.rightBarButtonType = .select
                }
            }
            .store(in: &self.cancellables)

        Publishers.CombineLatest(self.$keyword, self.$mediaKinds)
            .debounce(for: .milliseconds(300), scheduler: DispatchQueue.main)
            .removeDuplicates { lhs, rhs in
                lhs.0 == rhs.0 && lhs.1 == rhs.1
            }
            .dropFirst()
            .sink { [weak self] _, _ in
                self?.refresh()
            }
            .store(in: &self.cancellables)
    }

    func refresh() {
        self.refreshTask?.cancel()
        self.refreshTask = Task { [weak self] in
            guard let self = self else { return }
            do {
                try Task.checkCancellation()
                try await self.dataProvider.refresh(keyword: self.keyword, mediaKinds: self.mediaKinds)
                try Task.checkCancellation()
            } catch is CancellationError {
                // ignore
            } catch {
                print(error)
                Toast.error(error.localizedDescription)
            }
        }
    }

    func onDidSelectMedia(_ item: MediaID) {
        guard let index = self.dataProvider.dataSource.indexMaps[item] else { return }
        self.dataProvider.dataSource.updateCurrentIndex(index)
        self.coordinator?.onNavigateToMediaDetail(self, dataSource: self.dataProvider.dataSource)
    }

    func toggleSelection() {
        self.selectionManager.toggleEditing()
        self.navState.rightBarButtonType = self.selectionManager.isEditing ? .cancel : .select
    }

    func selectItem(_ id: MediaID) {
        if !self.selectionManager.isEditing {
            self.onDidSelectMedia(id)
            return
        }
        self.selectionManager.select(id)
    }

    func updateSearchQuery(_ keyword: String) {
        self.keyword = keyword
    }
}

extension LibraryViewModel: LibraryCellDataProviding {
    func isSelected(_ id: MediaID) -> Bool {
        self.selectionManager.isSelected(id)
    }

    func media(for id: MediaID) -> MediaEntity? {
        self.dataProvider.dataSource.item(for: id, preload: true)
    }

    func timeBucket(at index: Int) -> MediaTimeBucket? {
        self.dataProvider.sections[index]
    }
}
