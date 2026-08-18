//
//  Created by Nupzil on 2026/2/28.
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

import Foundation
import ProtoAPI

final class MediaUseCase {
    private let clientManager: GRPCClientManager
    init(clientManager: GRPCClientManager = .shared) {
        self.clientManager = clientManager
    }
    
    private func withMediaService<T>(_ action: @escaping (MediaServiceClient) async throws -> T) async throws -> T {
        try await self.clientManager.withClient { client in
            let service = PBMediaService.Client(wrapping: client)
            return try await action(service)
        }
    }
    
    func listMedia(request: ListMediaRequest) async throws -> MediaCollection {
        return try await self.withMediaService { client in
            let response = try await client.listMedia(request.toRPC())
            return MediaCollection(
                total: Int(response.total),
                items: response.media.map(MediaEntity.init),
                nextToken: response.hasNextToken ? response.nextToken : nil,
            )
        }
    }
    
    func listTimeBuckets(request: TimeBucketRequest) async throws -> [MediaTimeBucket] {
        return try await self.withMediaService { client in
            let response = try await client.timeLine(request.toRPC())
            return response.buckets.map {
                MediaTimeBucket(
                    count: Int($0.count),
                    dateStr: $0.dateStr,
                    endTimestamp: $0.endTimestamp,
                    startTimestamp: $0.startTimestamp,
                )
            }
        }
    }
    
    func statistics() async throws -> MediaLibrarySummary {
        return try await self.withMediaService { client in
            let res = try await client.statistics(PBStatisticsRequest())
            return MediaLibrarySummary(
                images: .init(count: Int(res.images.count), totalSize: res.images.totalSize),
                videos: .init(count: Int(res.videos.count), totalSize: res.videos.totalSize),
                trashCount: Int(res.trashCount),
                untaggedCount: Int(res.untaggedCount),
                favoriteCount: Int(res.favoriteCount),
                totalLibrarySize: res.totalLibrarySize,
            )
        }
    }
    
    func updateMedia(description: String) async throws {
        return try await self.withMediaService { client in
            _ = try await client.updateMedia(.with {
                $0.description_p = description
            })
        }
    }
    
    func trashMedia(mediaIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.trashMedia(.with {
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func restoreMedia(mediaIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.restoreMedia(.with {
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func restoreAllMedia() async throws {
        return try await self.withMediaService { client in
            _ = try await client.restoreAllMedia(PBRestoreAllMediaCommand())
        }
    }
    
    func purgeMedia(mediaIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.purgeMedia(.with {
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func emptyTrash() async throws {
        return try await self.withMediaService { client in
            _ = try await client.emptyTrash(PBEmptyTrashCommand())
        }
    }
    
    func favoriteMedia(mediaIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.favoriteMedia(.with {
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func unfavoriteMedia(mediaIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.unfavoriteMedia(.with {
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func setMediaTags(mediaId: Int64, tagIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.setMediaTags(.with {
                $0.tagIds = tagIds
                $0.mediaID = mediaId
            })
        }
    }
    
    func setMediaGroups(mediaId: Int64, groupIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.setMediaGroups(.with {
                $0.mediaID = mediaId
                $0.groupIds = groupIds
            })
        }
    }
    
    func attachTagsToMedia(mediaIds: [Int64], tagIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.attachTagsToMedia(.with {
                $0.tagIds = tagIds
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func detachTagsFromMedia(mediaIds: [Int64], tagIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.detachTagsFromMedia(.with {
                $0.tagIds = tagIds
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func addMediaToGroups(mediaIds: [Int64], groupIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.addMediaToGroups(.with {
                $0.groupIds = groupIds
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func removeMediaFromGroups(mediaIds: [Int64], groupIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.removeMediaFromGroups(.with {
                $0.groupIds = groupIds
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func moveMediaBetweenTags(mediaIds: [Int64], fromTagId: Int64, toTagIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.moveMediaBetweenTags(.with {
                $0.mediaIds = mediaIds
                $0.toTagIds = toTagIds
                $0.fromTagID = fromTagId
            })
        }
    }
    
    func moveMediaBetweenGroups(mediaIds: [Int64], fromGroupId: Int64, toGroupIds: [Int64]) async throws {
        return try await self.withMediaService { client in
            _ = try await client.moveMediaBetweenGroups(.with {
                $0.mediaIds = mediaIds
                $0.toGroupIds = toGroupIds
                $0.fromGroupID = fromGroupId
            })
        }
    }
}
