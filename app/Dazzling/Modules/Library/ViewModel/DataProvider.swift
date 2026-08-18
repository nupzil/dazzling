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

import Combine

final class LibraryDataProvider {
    private let pageSize: Int = 30
    private var keyword: String = ""
    private var mediaKinds: MediaKind = .all
    private let mediaUseCase: MediaUseCase

    private(set) var dataSource: MediaDataSource!
    @Published var sections: [MediaTimeBucket] = []

    init(mediaUseCase: MediaUseCase) {
        self.mediaUseCase = mediaUseCase
        self.dataSource = MediaDataSource { [weak self] token in
            guard let self = self else { throw DataError.deallocated }
            let request = ListMediaRequest(
                isDesc: true,
                pageSize: self.pageSize,
                pageToken: token ?? "",
                sortBy: .createdAt,
                scene: .all,
                filter: self.buildMediaFilter()
            )
            return try await self.mediaUseCase.listMedia(request: request)
        }
    }

    @MainActor
    func refresh(keyword: String?, mediaKinds: MediaKind?) async throws {
        self.keyword = keyword ?? .init()
        self.mediaKinds = mediaKinds ?? .all
        try await self.dataSource.refresh()
        self.sections = try await self.timeline()
    }
}

extension LibraryDataProvider {
    private func buildMediaFilter() -> MediaRequestConfig.MediaFilter {
        return .init(
            keyword: self.keyword,
            tagIds: [],
            groupIds: [],
            mediaKinds: self.mediaKinds,
            createdAfter: nil,
            createdBefore: nil,
            occurredAfter: nil,
            occurredBefore: nil
        )
    }
    
    private func timeline() async throws -> [MediaTimeBucket] {
        let request = TimeBucketRequest(
            precision: .day,
            scene: .all,
            filter: self.buildMediaFilter()
        )
        return try await self.mediaUseCase.listTimeBuckets(request: request)
    }
}
