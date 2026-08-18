//
//  Created by Nupzil on 2026/4/18.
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

final class MediaAnalyticsUseCase {
    private let clientManager: GRPCClientManager
    init(clientManager: GRPCClientManager = .shared) {
        self.clientManager = clientManager
    }
    
    private func withMediaAnalyticsService<T>(_ action: @escaping (MediaAnalyticsService) async throws -> T) async throws -> T {
        try await self.clientManager.withClient { client in
            let service = PBMediaAnalyticsService.Client(wrapping: client)
            return try await action(service)
        }
    }
    
   
    /// 媒体发现 - 返回一些相对冷门媒体
    func discoverMedia(limit: Int32) async throws -> [MediaEntity] {
        return try await self.withMediaAnalyticsService { client in
            let result = try await client.discover(.with { $0.limit = limit})
            return result.media.map(MediaEntity.init)
        }
    }
    
    /// 随机返回一批媒体
    func randomMedia(of kind: MediaKind, limit: Int32) async throws -> [MediaEntity]{
        return try await self.withMediaAnalyticsService { client in
            let result = try await client.shuffleAll(.with {
                $0.limit = limit
                $0.mediaTypes = kind.toRPC()
            })
            return result.media.map(MediaEntity.init)
        }
    }
    
    /// 随机返回一批热门媒体
    func trendingMedia(of kind: MediaKind, limit: Int32) async throws -> [MediaEntity]{
        return try await self.withMediaAnalyticsService { client in
            let result = try await client.trending(.with {
                $0.limit = limit
                $0.mediaTypes = kind.toRPC()
            })
            return result.media.map(MediaEntity.init)
        }
    }
   
}
