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

import Foundation

struct MediaRequestConfig {
    enum Scene {
        case all
        case tag
        case group
        case trash
        case favorite
    }

    /// 统一的过滤条件
    struct MediaFilter {
        let keyword: String
        let tagIds: [Int64]
        let groupIds: [Int64]
        let mediaKinds: MediaKind
        
        /// 媒体导入时间（媒体添加到系统的时间）
        let createdAfter: Date?
        let createdBefore: Date?
        
        /// 业务发生时间如: 添加到收藏时间、移动到回收站的时间、添加到分组的时间
        /// 这个只能配合 Scene 使用
        let occurredAfter: Date?
        let occurredBefore: Date?
        
        // 提供一个空过滤的便捷构造
        static var empty: MediaFilter {
            MediaFilter(
                keyword: "",
                tagIds: [],
                groupIds: [],
                mediaKinds: [],
                createdAfter: nil,
                createdBefore: nil,
                occurredAfter: nil,
                occurredBefore: nil,
            )
        }
    }
}


struct ListMediaRequest {
    enum SortField {
        case createdAt
        case occurredAt
        case ranking
        case fileSize
    }

    let isDesc: Bool
    let pageSize: Int
    let pageToken: String
    let sortBy: SortField
    let scene: MediaRequestConfig.Scene
    let filter: MediaRequestConfig.MediaFilter
}


struct TimeBucketRequest {
    enum Precision {
        case day
        case month
    }
    
    let precision: Precision
    let scene: MediaRequestConfig.Scene
    let filter: MediaRequestConfig.MediaFilter
}
