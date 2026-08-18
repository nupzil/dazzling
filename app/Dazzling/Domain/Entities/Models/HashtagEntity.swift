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

struct HashtagEntity: Identifiable, Equatable, Hashable {
    /// 自增ID
    let id: Int64

    /// 标签名字
    let name: String

    /// 相册内包含的媒体数目
    let mediaCount: Int

    /// 相册创建时间
    let createdAt: Date

    /// 是否没有任何关联
    var isEmpty: Bool {
        mediaCount == 0
    }
}

enum HashtagSortCriterion {
    case name(ascending: Bool)
    case count(ascending: Bool)
    case createdAt(ascending: Bool)
}

extension Array where Element == HashtagEntity {
    func sorted(by criterion: HashtagSortCriterion) -> [HashtagEntity] {
        switch criterion {
        case .name(let asc):
            return sorted {
                asc ? $0.name < $1.name : $0.name > $1.name
            }

        case .count(let asc):
            return sorted {
                asc ? $0.mediaCount < $1.mediaCount : $0.mediaCount > $1.mediaCount
            }

        case .createdAt(let asc):
            return sorted {
                asc ? $0.createdAt < $1.createdAt : $0.createdAt > $1.createdAt
            }
        }
    }
}

extension HashtagEntity {
    enum Validator {
        static let maxLength = 18
        
        enum ValidationResult: Equatable {
            case valid
            case empty
            case tooLong
            case invalidFormat
            case duplicated
            case remote(String)
            
            var message: String {
                switch self {
                case .valid:
                    return "命名符合规则"
                case .empty:
                    return "标签名不能为空"
                case .tooLong:
                    return "标签名最多 \(HashtagEntity.Validator.maxLength) 个字符"
                case .invalidFormat:
                    return "仅支持中文、英文、数字和下划线"
                case .duplicated:
                    return "标签名已存在"
                case .remote(let msg):
                    return msg
                }
            }
            
            var isValid: Bool {
                if case .valid = self { return true }
                return false
            }
        }
        
        // 清洗字符串：去空格、去特殊字符
        static func normalize(_ input: String) -> String {
            return input.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        }
        
        // 最终校验
        static func isValid(_ tag: String) -> Bool {
            // 正则解释：不允许空格，只允许字母、数字、下划线、中文
            // 注意：这里去掉了中间空格的可能
            let regex = "^[a-zA-Z0-9_\\u4e00-\\u9fa5]{1,\(maxLength)}$"
            return tag.range(of: regex, options: .regularExpression) != nil
        }
        
        static func validate(_ text: String, existing: Set<String>, current: String?) -> ValidationResult {
            let trimmed = normalize(text)
            
            if trimmed.isEmpty {
                return .empty
            }
            
            if trimmed.count > maxLength {
                return .tooLong
            }
            
            if !isValid(trimmed) {
                return .invalidFormat
            }
            
            // 第四步：查重校验（使用大小写不敏感的归一化比较）
            let normalizedInput = normalize(trimmed)
            let normalizedCurrent = current.map { normalize($0) }
            
            // 如果和自己一样，直接通过
            if normalizedInput == normalizedCurrent { return .valid }
            
            let lowercasedSet = Set(existing.map { $0.lowercased() })
            
            if lowercasedSet.contains(normalizedInput) {
                return .duplicated
            }
            
            return .valid
        }
        
        static func validate(_ input: String) -> ValidationResult {
            let trimmed = input.trimmingCharacters(in: .whitespacesAndNewlines)
            
            if trimmed.isEmpty { return .empty }
            if trimmed.count > maxLength { return .tooLong }
            if !isValid(trimmed) { return .invalidFormat }
            
            return .valid
        }
    }
}
