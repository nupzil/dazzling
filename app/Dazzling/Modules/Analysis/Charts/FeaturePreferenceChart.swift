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

struct FeaturePreferenceChart: View {
    let data: [FeatureEngagement]
    let themeColor: Color

    private var items: [FeatureEngagement] {
        data.sorted { $0.engagementScore > $1.engagementScore }
            .prefix(5)
            .map { $0 }
    }

    var body: some View {
        let maxScore = items.first?.engagementScore ?? 1

        VStack(spacing: 14) {
            ForEach(Array(items.enumerated()), id: \.element.id) { index, item in
                row(item: item, maxScore: maxScore, isTop: index == 0)
            }
        }
    }

    private func row(item: FeatureEngagement, maxScore: Int, isTop: Bool) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text("\(item.text)")
                    .font(.system(size: 13, weight: .semibold))

                Spacer()

                HStack(spacing: 4) {
                    Image(systemName: "flame.fill")
                        .font(.system(size: 10))
                        .foregroundColor(isTop ? .orange : themeColor.opacity(0.8))

                    Text("\(item.engagementScore)")
                        .font(.system(size: 12, weight: .bold, design: .rounded))
                        .monospacedDigit()
                        .foregroundColor(.primary)
                }
            }

            GeometryReader { geo in
                ZStack(alignment: .leading) {
                    Capsule().fill(themeColor.opacity(0.08))
                    Capsule()
                        .fill(themeColor.gradient)
                        .frame(width: CGFloat(item.engagementScore) / CGFloat(maxScore) * geo.size.width)
                }
            }
            .frame(height: 6)
        }
        .opacity(isTop ? 1.0 : 0.85)
    }
}
