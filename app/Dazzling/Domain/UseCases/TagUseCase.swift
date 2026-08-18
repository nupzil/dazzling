//
//  Created by Nupzil on 2026/3/20.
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

final class TagUseCase {
    private let clientManager: GRPCClientManager
    
    init(clientManager: GRPCClientManager = .shared) {
        self.clientManager = clientManager
    }
    
    private func withTagService<T>(_ action: @escaping (TagServiceClient) async throws -> T) async throws -> T {
        try await self.clientManager.withClient { client in
            let service = PBTagService.Client(wrapping: client)
            return try await action(service)
        }
    }
    
    func listTag() async throws -> [HashtagEntity] {
        return try await self.withTagService { client in
            let response = try await client.listTag(PBListTagRequest())
            return response.tag.map { HashtagEntity(from: $0) }.sorted(by: .count(ascending: false))
        }
    }
    
    func createTag(tagName: String) async throws {
        return try await self.withTagService { client in
            _ = try await client.createTag(.with{
                $0.name = tagName
            })
        }
    }
    
    func updateTag(tagId: Int64, tagName: String) async throws {
        return try await self.withTagService { client in
            _ = try await client.updateTag(.with{
                $0.id = tagId
                $0.name = tagName
            })
        }
    }
    
    func deleteTags(tagIds: [Int64]) async throws {
        return try await self.withTagService { client in
            _ = try await client.deleteTags(.with{
                $0.tagIds = tagIds
            })
        }
    }
    
    func mergeTags(sourceIds: [Int64], targetId: Int64) async throws {
        return try await self.withTagService { client in
            _ = try await client.mergeTags(.with{
                $0.targetID = targetId
                $0.sourceIds = sourceIds
            })
        }
        
    }
}
