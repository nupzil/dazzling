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

import UIKit

protocol AnalysisViewModelNavigationDelegate: AnyObject {
    func showSettings(_ viewModel: AnalysisViewModel)
}

final class AnalysisViewModel: ObservableObject {
    private var currentTask: Task<Void, Never>?

    weak var navigationDelegate: AnalysisViewModelNavigationDelegate?

    struct MediaLibrarySummary {
        let imageCount: Int
        let videoCount: Int

        let imageTotalSize: Int64
        let videoTotalSize: Int64

        let totalLibrarySize: Int64

        var totalCount: Int { self.imageCount + self.videoCount }

        var totalSize: Int64 { self.imageTotalSize + self.videoTotalSize }

        static let empty = MediaLibrarySummary(
            imageCount: 0,
            videoCount: 0,
            imageTotalSize: 0,
            videoTotalSize: 0,
            totalLibrarySize: 0
        )
    }

    @Published var hotTags: [HashtagEntity] = []
    @Published private(set) var summary: MediaLibrarySummary = .empty

    func refresh() {
        self.currentTask?.cancel()
        self.currentTask = Task(priority: .userInitiated) {
            do {
                let tagUseCase = AppContainer.shared.tagUseCase
                let mediaUseCase = AppContainer.shared.mediaUseCase

                async let tagsFetch = tagUseCase.listTag()
                async let summaryFetch = mediaUseCase.statistics()

                let (allTags, summary) = try await (tagsFetch, summaryFetch)
                try Task.checkCancellation()
                self.summary = .init(
                    imageCount: summary.images.count,
                    videoCount: summary.videos.count,
                    imageTotalSize: summary.images.totalSize,
                    videoTotalSize: summary.videos.totalSize,
                    totalLibrarySize: summary.totalLibrarySize
                )
                self.hotTags = allTags.sorted(by: .count(ascending: false))

            } catch is CancellationError {
                /// ignore
            } catch {
                print(error)
                Toast.error(error.localizedDescription)
            }
        }
    }

    func showSettings() {
        self.navigationDelegate?.showSettings(self)
    }
}
