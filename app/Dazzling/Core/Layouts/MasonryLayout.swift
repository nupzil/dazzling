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

import SwiftUI

struct MasonryLayout: Layout {
    var columns: Int = 2
    var spacing: CGFloat = 12
    // 增加一个比例因子，默认 2.0
    var maxHeightMultiplier: CGFloat = 2.0

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let width = proposal.replacingUnspecifiedDimensions().width
        let columnWidth = (width - CGFloat(columns - 1) * spacing) / CGFloat(columns)
        
        // 动态计算最大高度限制
        let dynamicMaxHeight = columnWidth * maxHeightMultiplier
        
        var columnHeights = Array(repeating: CGFloat(0), count: columns)

        for subview in subviews {
            let idealHeight = subview.dimensions(in: ProposedViewSize(width: columnWidth, height: nil)).height
            let height = min(idealHeight, dynamicMaxHeight)
            
            if let minHeightIndex = columnHeights.enumerated().min(by: { $0.element < $1.element })?.offset {
                columnHeights[minHeightIndex] += height + spacing
            }
        }
        return CGSize(width: width, height: columnHeights.max() ?? 0)
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let columnWidth = (bounds.width - CGFloat(columns - 1) * spacing) / CGFloat(columns)
        let dynamicMaxHeight = columnWidth * maxHeightMultiplier

        var columnHeights = Array(repeating: bounds.minY, count: columns)

        for subview in subviews {
            let idealHeight = subview.dimensions(in: ProposedViewSize(width: columnWidth, height: nil)).height
            let height = min(idealHeight, dynamicMaxHeight)
            
            if let minHeightIndex = columnHeights.enumerated().min(by: { $0.element < $1.element })?.offset {
                let x = bounds.minX + CGFloat(minHeightIndex) * (columnWidth + spacing)
                subview.place(
                    at: CGPoint(x: x, y: columnHeights[minHeightIndex]),
                    proposal: ProposedViewSize(width: columnWidth, height: height)
                )
                columnHeights[minHeightIndex] += height + spacing
            }
        }
    }
}
