//
//  Created by Nupzil on 2026/4/27.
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

struct HashtagRankingChart: View {
    let themeColor: Color
    @EnvironmentObject var viewModel: AnalysisViewModel

    private var items: [HashtagEntity] {
        Array(viewModel.hotTags.prefix(10))
    }

    var body: some View {
        let maxValue = items.first?.mediaCount ?? 1

        VStack(spacing: 14) {
            ForEach(Array(items.enumerated()), id: \.element.id) { index, item in
                row(item: item, max: maxValue, isTop: index == 0)
            }
        }
    }

    private func row(item: HashtagEntity, max: Int, isTop: Bool) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text(item.name)
                    .font(.system(size: 13, weight: .semibold))

                Spacer()
                Text("\(item.mediaCount) 项")
                    .font(.system(size: 11, design: .rounded))
                    .monospacedDigit()
                    .foregroundColor(themeColor)
            }
            GeometryReader { geo in
                ZStack(alignment: .leading) {
                    Capsule().fill(themeColor.opacity(0.08))
                    Capsule()
                        .fill(themeColor.gradient)
                        .frame(width: CGFloat(item.mediaCount) / CGFloat(max) * geo.size.width)
                }
            }
            .frame(height: 6)
        }
        .opacity(isTop ? 1.0 : 0.85)
    }
}
