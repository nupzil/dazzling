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

final class GroupUseCase {
    private let clientManager: GRPCClientManager
    
    init(clientManager: GRPCClientManager = .shared) {
        self.clientManager = clientManager
    }
    
    private func withGroupService<T>(_ action: @escaping (GroupServiceClient) async throws -> T) async throws -> T {
        try await self.clientManager.withClient { client in
            let service = PBGroupService.Client(wrapping: client)
            return try await action(service)
        }
    }
    
    func listGroup() async throws -> [GroupEntity] {
        return try await self.withGroupService { client in
            let response = try await client.listGroup(PBListGroupRequest())
            return response.group.map { GroupEntity(from: $0) }
        }
    }
    
    func createGroup(title: String, description: String) async throws {
        return try await self.withGroupService { client in
            _ = try await client.createGroup(.with {
                $0.title = title
                $0.description_p = description
            })
        }
    }
    
    func updateGroup(groupId: Int64, title: String, description: String?) async throws {
        return try await self.withGroupService { client in
            _ = try await client.updateGroup(.with {
                $0.id = groupId
                $0.title = title
                if let desc = description {
                    $0.description_p = desc
                } else {
                    $0.clearDescription_p()
                }
            })
        }
    }
    
    func deleteGroups(groupIds: [Int64]) async throws {
        return try await self.withGroupService { client in
            _ = try await client.deleteGroups(.with {
                $0.groupIds = groupIds
            })
        }
    }
    
    func setGroupCover(groupId: Int64, cover_id: Int64?) async throws {
        return try await self.withGroupService { client in
            _ = try await client.setGroupCover(.with {
                $0.groupID = groupId
                if let c = cover_id {
                    $0.coverID = c
                }
            })
        }
    }
    
    func mergeGroups(sourceIds: [Int64], targetId: Int64) async throws {
        return try await self.withGroupService { client in
            _ = try await client.mergeGroups(.with {
                $0.targetID = targetId
                $0.sourceIds = sourceIds
            })
        }
    }
    
    func addMembersToGroup(groupId: Int64, mediaIds: [Int64]) async throws {
        return try await self.withGroupService { client in
            _ = try await client.addMembersToGroup(.with {
                $0.groupID = groupId
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func removeMembersFromGroup(groupId: Int64, mediaIds: [Int64]) async throws {
        return try await self.withGroupService { client in
            _ = try await client.removeMembersFromGroup(.with {
                $0.groupID = groupId
                $0.mediaIds = mediaIds
            })
        }
    }
    
    func clearGroupMembers(groupIds: [Int64]) async throws {
        return try await self.withGroupService { client in
            _ = try await client.clearGroupMembers(.with {
                $0.groupIds = groupIds
            })
        }
    }
    
    func moveGroupMember(groupId: Int64, mediaId: Int64, prevId: Int64, nextId: Int64) async throws {
        return try await self.withGroupService { client in
            _ = try await client.moveGroupMember(.with {
                $0.groupID = groupId
                $0.mediaID = mediaId
                $0.prevID = prevId
                $0.nextID = nextId
            })
        }
    }
    
    func reorderGroups(orderedIds: [Int64]) async throws {
        return try await self.withGroupService { client in
            _ = try await client.reorderGroups(.with {
                $0.orderedIds = orderedIds
            })
        }
    }
    
    func sortGroupMembers(groupId: Int64, orderedIds: [Int64]) async throws {
        return try await self.withGroupService { client in
            _ = try await client.sortGroupMembers(.with {
                $0.groupID = groupId
                $0.orderedIds = orderedIds
            })
        }
    }
}
