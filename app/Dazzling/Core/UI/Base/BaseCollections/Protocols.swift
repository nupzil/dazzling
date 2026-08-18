import UIKit

//
//  Created by Nupzil on 2026/4/2.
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

import UIKit

enum MediaSection: Hashable, Sendable {
    case main
    case secondary // 次级列表（如相关推荐）
    case features // 功能区（如相册顶部的操作按钮组）
    case custom(String) // 兜底方案：如果真有特殊页面，用字符串区分
}

protocol MediaPreviewContextMenuProviding: AnyObject {
    var previewSourceView: UIImageView { get }
}


protocol MediaEntityProvider: AnyObject {
    func entity(for id: MediaID) -> MediaEntity?
    func isSelected(_ id: MediaID) -> Bool
}

protocol CollectionLayoutFactory {
    var columnCount: Int { get set }
    func makeLayout() -> UICollectionViewLayout
    func updateLayout(_ layout: UICollectionViewLayout, for columnCount: Int) -> Bool
}

extension CollectionLayoutFactory {
    func updateLayout(_ layout: UICollectionViewLayout, for columnCount: Int) -> Bool {
        return false
    }
}

extension CollectionLayoutFactory {
    func calculateProgress(for index: Int, totalCount: Int) -> CGFloat {
        guard totalCount > 0 else { return 0 }

        // 逻辑行计算
        let totalRows = ceil(Double(totalCount) / Double(columnCount))
        let currentRow = floor(Double(index) / Double(columnCount))

        // 防止除以零（只有一行的情况）
        if totalRows <= 1 { return 0 }

        return CGFloat(currentRow / (totalRows - 1))
    }
}

protocol ScalableLayoutFactory: CollectionLayoutFactory {
    var steps: [Int] { get }
    var columnCount: Int { get set }
    var columnRange: ClosedRange<Int> { get }
    var canZoomIn: Bool { get }
    var canZoomOut: Bool { get }
    var persistenceKey: String { get }
    func nextStep(isZoomingIn: Bool) -> Int
}

extension ScalableLayoutFactory {
    var canZoomIn: Bool {
        return columnCount > columnRange.lowerBound
    }

    var canZoomOut: Bool {
        return columnCount < columnRange.upperBound
    }

    var persistenceKey: String {
        return "\(String(describing: type(of: self)))_ColumnCount"
    }

    func nextStep(isZoomingIn: Bool) -> Int {
        let steps = self.steps
        guard let currentIndex = steps.firstIndex(of: columnCount) else { return columnCount }

        if isZoomingIn {
            // 放大，列数变少
            return currentIndex > 0 ? steps[currentIndex - 1] : steps[currentIndex]
        } else {
            // 缩小，列数变多
            return currentIndex < steps.count - 1 ? steps[currentIndex + 1] : steps[currentIndex]
        }
    }
}
