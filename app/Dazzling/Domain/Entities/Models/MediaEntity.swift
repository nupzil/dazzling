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

struct MediaEntity: Identifiable, Equatable, Hashable {
    let id: Int64
    
    let type: MediaKind
    
    let description: String
    
    let coverURL: URL
    
    let blurhash: String
    
    let width: Int
    
    let height: Int
    
    /// 如果是图片的话为 0
    let duration: Double
    
    let fileSize: Int64
    
    let isFavorite: Bool
    
    let tags: [EntityRef]
    
    let groups: [EntityRef]
    
    let createdAt: Date

    let updatedAt: Date
    
    let trashedAt: Date?
    
    let favoritedAt: Date?
    
    let image: ImageEntity?
    
    let video: VideoEntity?
}

extension MediaEntity {
    var size: CGSize {
        CGSize(width: width, height: height)
    }
    
    var aspectRatio: CGFloat {
        guard height > 0 else { return 1.0 }
        return CGFloat(width) / CGFloat(height)
    }
    
    var sizeDisplay: String {
        ByteCountFormatter.string(fromByteCount: fileSize, countStyle: .file)
    }
    
    var durationText: String {
        let total = Int(duration)
        let h = total / 3600
        let m = (total % 3600) / 60
        let s = total % 60

        if h > 0 {
            return String(format: "%d:%02d:%02d", h, m, s)
        } else {
            return String(format: "%d:%02d", m, s)
        }
    }

    var durationDisplay: String? {
        guard type.isVideo else { return nil }
        let formatter = DateComponentsFormatter()
        formatter.allowedUnits = [.minute, .second]
        formatter.unitsStyle = .positional
        formatter.zeroFormattingBehavior = .pad
        return formatter.string(from: duration)
    }
}

extension Array where Element == MediaEntity {
    func sorted(by criterion: MediaSortCriterion) -> [MediaEntity] {
        switch criterion {
        case .latest:
            return sorted { $0.updatedAt > $1.updatedAt }
        }
    }
}

enum MediaSortCriterion {
    case latest
}
