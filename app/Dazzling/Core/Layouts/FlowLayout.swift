//
//  Created by Nupzil on 2026/4/13.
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

struct FlowLayout: Layout {
    var spacing: CGFloat

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let rows = layoutRows(proposal: proposal, subviews: subviews)
        // 计算总高度：最后一行底部的位置
        let height = rows.last?.frame.maxY ?? 0
        return CGSize(width: proposal.width ?? 0, height: height)
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let rows = layoutRows(proposal: proposal, subviews: subviews)
        for row in rows {
            for (index, subview) in row.subviews.enumerated() {
                let x = row.xOffsets[index] + bounds.minX
                let y = row.yOffset + bounds.minY
                subview.place(at: CGPoint(x: x, y: y), proposal: .unspecified)
            }
        }
    }

    struct Row {
        var subviews: [LayoutSubview]
        var xOffsets: [CGFloat]
        var yOffset: CGFloat
        var frame: CGRect
    }

    private func layoutRows(proposal: ProposedViewSize, subviews: Subviews) -> [Row] {
        var rows: [Row] = []
        var currentRowSubviews: [LayoutSubview] = []
        var currentRowX: CGFloat = 0
        var currentRowY: CGFloat = 0
        var currentRowMaxHeight: CGFloat = 0
        let maxWidth = proposal.width ?? 0

        for subview in subviews {
            let size = subview.sizeThatFits(.unspecified)
            if currentRowX + size.width > maxWidth && !currentRowSubviews.isEmpty {
                // 换行
                rows.append(makeRow(currentRowSubviews, y: currentRowY, maxHeight: currentRowMaxHeight))
                currentRowY += currentRowMaxHeight + spacing
                currentRowSubviews = [subview]
                currentRowX = size.width + spacing
                currentRowMaxHeight = size.height
            } else {
                currentRowSubviews.append(subview)
                currentRowX += size.width + spacing
                currentRowMaxHeight = max(currentRowMaxHeight, size.height)
            }
        }
        if !currentRowSubviews.isEmpty {
            rows.append(makeRow(currentRowSubviews, y: currentRowY, maxHeight: currentRowMaxHeight))
        }
        return rows
    }

    private func makeRow(_ subviews: [LayoutSubview], y: CGFloat, maxHeight: CGFloat) -> Row {
        var xOffsets: [CGFloat] = []
        var currentX: CGFloat = 0
        for subview in subviews {
            xOffsets.append(currentX)
            currentX += subview.sizeThatFits(.unspecified).width + spacing
        }
        return Row(subviews: subviews, xOffsets: xOffsets, yOffset: y, frame: CGRect(x: 0, y: y, width: currentX, height: maxHeight))
    }
}
