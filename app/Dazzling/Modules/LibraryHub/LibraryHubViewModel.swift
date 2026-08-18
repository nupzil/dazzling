//
//  Created by Nupzil on 2026/4/4.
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

protocol LibraryHubViewModelNavigationDelegate: AnyObject {
    func showSettings(_ viewModel: LibraryHubViewModel)

    func viewModel(_ viewModel: LibraryHubViewModel, didSelect entry: CollectionEntry)
}

final class LibraryHubViewModel: ObservableObject {
    private var currentTask: Task<Void, Never>?

    weak var navigationDelegate: LibraryHubViewModelNavigationDelegate?

    @Published private(set) var smartItems: [CollectionRowItem] = LibraryHubViewModel.makeSmartItems(
        totalCount: 0,
        imageCount: 0,
        videoCount: 0,
        favoriteCount: 0,
        trashCount: 0
    )

    @Published private(set) var tagItems: [CollectionRowItem] = []

    @Published private(set) var albumItems: [CollectionRowItem] = []

    func refresh() {
        currentTask?.cancel()
        currentTask = Task(priority: .userInitiated) {
            do {
                let tagUseCase = AppContainer.shared.tagUseCase
                let groupUseCase = AppContainer.shared.groupUseCase
                let mediaUseCase = AppContainer.shared.mediaUseCase

                async let tagsFetch = tagUseCase.listTag()
                async let groupsFetch = groupUseCase.listGroup()
                async let summaryFetch = mediaUseCase.statistics()

                let (allTags, allGroups, summary) = try await (tagsFetch, groupsFetch, summaryFetch)
                try Task.checkCancellation()
                self.tagItems = allTags.map {
                    CollectionRowItem(title: $0.name, entry: .tag(ref: .init(id: $0.id, name: $0.name)), count: $0.mediaCount)
                }

                self.albumItems = allGroups.map {
                    CollectionRowItem(
                        title: $0.name,
                        entry: .album(ref: .init(id: $0.id, name: $0.name)),
                        count: $0.mediaCount,
                        coverImageURL: $0.coverURL
                    )
                }

                let totalCount = summary.images.count + summary.videos.count

                self.smartItems = Self.makeSmartItems(
                    totalCount: totalCount,
                    imageCount: summary.images.count,
                    videoCount: summary.videos.count,
                    favoriteCount: summary.favoriteCount,
                    trashCount: summary.trashCount
                )
            } catch is CancellationError {
                /// ignore
            } catch {
                print(error)
                Toast.error(error.localizedDescription)
            }
        }
    }

    func didSelect(_ entry: CollectionEntry) {
        navigationDelegate?.viewModel(self, didSelect: entry)
    }

    func navigateToAlbumList() {
        navigationDelegate?.viewModel(self, didSelect: .allAlbums)
    }

    func navigateToTagList() {
        navigationDelegate?.viewModel(self, didSelect: .allTags)
    }

    private static func makeSmartItems(totalCount: Int, imageCount: Int, videoCount: Int, favoriteCount: Int, trashCount: Int) -> [CollectionRowItem] {
        [
            CollectionRowItem(title: "全部媒体", entry: .media, count: totalCount, iconName: "square.stack", iconColor: .blue),
            CollectionRowItem(title: "全部图片", entry: .photos, count: imageCount, iconName: "photo", iconColor: .green),
            CollectionRowItem(title: "全部视频", entry: .videos, count: videoCount, iconName: "video", iconColor: .orange),
            CollectionRowItem(title: "个人收藏", entry: .favorites, count: favoriteCount, iconName: "heart", iconColor: .pink),
            CollectionRowItem(title: "最近删除", entry: .recentlyDeleted, count: trashCount, iconName: "trash", iconColor: .red)
        ]
    }
    
    func showSettings() {
        self.navigationDelegate?.showSettings(self)
    }
}
