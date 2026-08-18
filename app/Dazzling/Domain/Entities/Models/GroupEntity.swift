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

import Foundation

struct GroupEntity: Identifiable, Equatable {
    /// 自增ID
    let id: Int64

    /// 相册名字
    let name: String

    /// 相册内包含的媒体数目
    let mediaCount: Int

    /// 相册描述
    let description: String

    /// 相册封面媒体 ID - 只要相册内存在媒体, 那么就必定存在值
    let coverId: Int64?

    /// 相册封面图片
    let coverURL: URL?

    /// 相册创建时间
    let createdAt: Date

    /// 相册更新时间
    let updatedAt: Date

    /// 是否为空相册
    var isEmpty: Bool {
        self.mediaCount == 0
    }
}

extension Array where Element == GroupEntity {
    func sorted(by criterion: GroupSortCriterion) -> [GroupEntity] {
        switch criterion {
        case .name:
            return self.sorted { $0.name < $1.name }
        case .latest:
            return self.sorted { $0.updatedAt > $1.updatedAt }
        case .count:
            return self.sorted { $0.mediaCount > $1.mediaCount }
        }
    }
}

enum GroupSortCriterion {
    case name, latest, count
}
