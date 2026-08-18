//
//  Created by Nupzil on 2026/3/21.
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

import ProtoAPI

extension MediaRequestConfig.Scene {
    func toRPC() -> PBTimelineRequest.Scene {
        switch self {
        case .tag: return .tag
        case .group: return .group
        case .trash: return .trash
        case .favorite: return .favorite
        case .all: return .unspecified
        }
    }
}

extension MediaRequestConfig.MediaFilter {
    func toRPC() -> PBMediaFilter {
        var pb = PBMediaFilter()

        pb.tagIds = self.tagIds
        pb.groupIds = self.groupIds
        pb.mediaTypes = self.mediaKinds.toRPC()

        if !self.keyword.isEmpty {
            pb.keyword = self.keyword
        }

        self.createdAfter.map { pb.createdAfter = .init(date: $0) }
        self.createdBefore.map { pb.createdBefore = .init(date: $0) }

        self.occurredAfter.map { pb.occurredAfter = .init(date: $0) }
        self.occurredBefore.map { pb.occurredBefore = .init(date: $0) }
        return pb
    }
}

extension ListMediaRequest.SortField {
    func toRPC() -> PBListMediaRequest.SortField {
        switch self {
        case .createdAt: return .createdAt
        case .occurredAt: return .occurredAt
        case .ranking: return .ranking
        case .fileSize: return .fileSize
        }
    }
}

extension ListMediaRequest {
    func toRPC() -> PBListMediaRequest {
        var pb = PBListMediaRequest()
        pb.scene = self.scene.toRPC()
        pb.filter = self.filter.toRPC()
        pb.isDesc = self.isDesc
        pb.pageSize = Int32(self.pageSize)
        pb.sortBy = self.sortBy.toRPC()

        if self.pageToken.isEmpty {
            pb.clearPageToken()
        } else {
            pb.pageToken = pageToken
        }

        return pb
    }
}

extension TimeBucketRequest.Precision {
    func toRPC() -> PBTimelineRequest.Precision {
        switch self {
        case .day: return .day
        case .month: return .month
        }
    }
}

extension TimeBucketRequest {
    func toRPC() -> PBTimelineRequest {
        var pb = PBTimelineRequest()
        pb.scene = self.scene.toRPC()
        pb.filter = self.filter.toRPC()
        pb.precision = self.precision.toRPC()
        return pb
    }
}
