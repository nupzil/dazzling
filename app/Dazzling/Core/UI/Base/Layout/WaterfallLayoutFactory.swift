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

class WaterfallLayoutFactory: CollectionLayoutFactory, ScalableLayoutFactory {
    static let DefaultColumnCount = 2
    
    var steps: [Int] = [1, 2, 3]
    
    var columnCount: Int = WaterfallLayoutFactory.DefaultColumnCount
    
    var columnRange: ClosedRange<Int> = 1 ... 3
    
    init() {
        let savedValue = UserDefaults.standard.integer(forKey: persistenceKey)
        self.columnCount = columnRange.contains(savedValue) ? savedValue : Self.DefaultColumnCount
    }
    
    func makeLayout() -> UICollectionViewLayout {
        return WaterfallLayout(numberOfColumns: columnCount)
    }
    
    func updateLayout(_ layout: UICollectionViewLayout, for columnCount: Int) -> Bool {
        guard let waterfall = layout as? WaterfallLayout else { return true }
        waterfall.updateColumnCount(columnCount)
        waterfall.invalidateLayout()
        return true
    }
}

protocol WaterfallLayoutDelegate: AnyObject {
    // 必须实现：返回图片/内容的高度
    func collectionView(_ collectionView: UICollectionView, layout: WaterfallLayout, heightForItemAt indexPath: IndexPath) -> CGFloat
    func mediaID(at indexPath: IndexPath) -> String?
}

class WaterfallLayout: UICollectionViewLayout {
    private var numberOfColumns: Int
    private let cellPadding: CGFloat
    weak var delegate: WaterfallLayoutDelegate?
        
    // MARK: - Layout Cache

    private var cache: [UICollectionViewLayoutAttributes] = []
    private var idSequence: [String] = []
    
    // 记录每一项放置后的两列高度快照，用于精确回溯
    private var columnHeightsHistory: [[CGFloat]] = [[0, 0]]
    private var contentHeight: CGFloat = 0

    init(numberOfColumns: Int = 2, cellPadding: CGFloat = 6) {
        self.cellPadding = cellPadding
        self.numberOfColumns = numberOfColumns
        super.init()
    }
    
    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }
    
    private var contentWidth: CGFloat {
        guard let collectionView = collectionView else { return 0 }
        let insets = collectionView.contentInset
        return collectionView.bounds.width - (insets.left + insets.right)
    }

    override var collectionViewContentSize: CGSize {
        return CGSize(width: contentWidth, height: contentHeight)
    }
    
    override func prepare() {
        guard let collectionView = collectionView else { return }
        let itemCount = collectionView.numberOfItems(inSection: 0)
            
        // 如果当前缓存已满，说明无需重算
        guard itemCount > cache.count else { return }
            
        let columnWidth = contentWidth / CGFloat(numberOfColumns)
        var xOffset: [CGFloat] = []
        for column in 0..<numberOfColumns {
            xOffset.append(CGFloat(column) * columnWidth)
        }
            
        // 从上次停止的地方开始增量计算
        for item in cache.count..<itemCount {
            let indexPath = IndexPath(item: item, section: 0)
                
            // 记录当前的 ID 序列
            if let mID = delegate?.mediaID(at: indexPath) {
                idSequence.append(mID)
            }
                
            // 获取高度
            let itemHeight = delegate?.collectionView(collectionView, layout: self, heightForItemAt: indexPath) ?? 200
            let totalHeight = itemHeight + (cellPadding * 2)
                
            // 找到当前最短的列
            var currentColumnHeights = columnHeightsHistory.last ?? [0, 0]
            let column = currentColumnHeights[0] <= currentColumnHeights[1] ? 0 : 1
                
            // 计算 Frame
            let frame = CGRect(
                x: xOffset[column],
                y: currentColumnHeights[column],
                width: columnWidth,
                height: totalHeight
            )
            let insetFrame = frame.insetBy(dx: cellPadding, dy: cellPadding)
                
            let attributes = UICollectionViewLayoutAttributes(forCellWith: indexPath)
            attributes.frame = insetFrame
            cache.append(attributes)
                
            // 更新状态并存入历史快照
            currentColumnHeights[column] += totalHeight
            columnHeightsHistory.append(currentColumnHeights)
            contentHeight = max(contentHeight, currentColumnHeights.max() ?? 0)
        }
    }

    override func layoutAttributesForElements(in rect: CGRect) -> [UICollectionViewLayoutAttributes]? {
        return cache.filter { $0.frame.intersects(rect) }
    }

    override func layoutAttributesForItem(at indexPath: IndexPath) -> UICollectionViewLayoutAttributes? {
        guard indexPath.item < cache.count else { return nil }
        return cache[indexPath.item]
    }

    override func shouldInvalidateLayout(forBoundsChange newBounds: CGRect) -> Bool {
        // 如果宽度变了（旋转屏幕），必须全量重算
        if newBounds.width != collectionView?.bounds.width {
            invalidateFull()
            return true
        }
        return false
    }
    
    func updateColumnCount(_ columnCount: Int) {
        numberOfColumns = columnCount
        invalidateFull()
    }
    
    func invalidateFull() {
        cache.removeAll()
        idSequence.removeAll()
        columnHeightsHistory = [[0, 0]]
        contentHeight = 0
        invalidateLayout()
    }

    func invalidateCache(from mediaID: String) {
        guard let index = idSequence.firstIndex(of: mediaID) else { return }
            
        // 1. 裁剪序列和属性缓存
        idSequence = Array(idSequence.prefix(index))
        cache = Array(cache.prefix(index))
            
        // 2. 恢复到该 Index 之前的列高度状态
        columnHeightsHistory = Array(columnHeightsHistory.prefix(index + 1))
        contentHeight = columnHeightsHistory.last?.max() ?? 0
            
        invalidateLayout()
    }
}
