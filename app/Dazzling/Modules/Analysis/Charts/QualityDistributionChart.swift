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

import Charts
import SwiftUI

struct QualityDistributionChart: View {
    let data: [TierData]
    
    @State private var selectedTier: QualityTier? = nil
    
    private var totalCount: Int {
        data.reduce(0) { $0 + $1.count }
    }
    
    var body: some View {
        VStack(spacing: 20) {
            HStack(spacing: 36) {
                ZStack {
                    Chart(data) { item in
                        SectorMark(
                            angle: .value("Count", item.count),
                            innerRadius: .ratio(0.68),
                            outerRadius: .ratio(selectedTier == item.tier ? 0.98 : 0.96),
                            angularInset: 1.0
                        )
                        .foregroundStyle(item.tier.color)
                        .opacity(opacity(for: item.tier))
                        .cornerRadius(2)
                    }
                    .frame(width: 140)
                    .animation(.easeOut(duration: 0.15), value: selectedTier)
                    
                    VStack(spacing: 3) {
                        if let selectedTier, let item = data.first(where: { $0.tier == selectedTier }) {
                            Text(item.tier.rawValue)
                                .font(.system(size: 11, weight: .bold))
                                .foregroundColor(.primary)
                            
                            Text("\(item.count)")
                                .font(.system(size: 24, weight: .bold, design: .rounded))
                                .contentTransition(.numericText())
                        }
                    }
                }
                VStack(alignment: .leading, spacing: 12) {
                    ForEach(data) { item in
                        legendRow(item)
                    }
                }
            }
            
            HStack(spacing: 10) {
                // Tag(icon: "sun.max.fill", text: "HDR 42%")
                // Tag(icon: "bolt.fill", text: "HEVC 90%")
                // 1. 亮度维度 (视频 + 图片)
                Tag(icon: "sun.max.fill", text: "HDR 活跃 42%")
                // 2. 效率维度 (HEVC + HEIC)
                // 使用 leaf 图标体现“高效/节能/省空间”
                Tag(icon: "leaf.fill", text: "高效编码 88%")
                // 3. 空间精细度 (4K + 高像素图片)
                Tag(icon: "viewfinder", text: "超清资产 65%")
                Spacer()
            }
        }
        .onAppear {
            selectedTier = data.max(by: { $0.count < $1.count })?.tier
        }
    }
    
    @ViewBuilder
    func legendRow(_ item: TierData) -> some View {
        HStack(spacing: 10) {
            Capsule()
                .fill(item.tier.color)
                .frame(width: 4, height: 16)
            
            VStack(alignment: .leading, spacing: 1) {
                Text(item.tier.rawValue)
                    .font(.system(size: 13, weight: selectedTier == item.tier ? .bold : .regular))
                
                Text("\(percentage(item))%")
                    .font(.system(size: 10))
                    .foregroundColor(.secondary)
            }
        }
        .opacity(opacity(for: item.tier))
        .scaleEffect(selectedTier == item.tier ? 1.04 : 1.0)
        .onTapGesture {
            withAnimation(.easeOut(duration: 0.15)) {
                selectedTier = (selectedTier == item.tier ? nil : item.tier)
            }
        }
    }
    
    private func opacity(for tier: QualityTier) -> Double {
        guard let selectedTier else { return 1.0 }
        return selectedTier == tier ? 1.0 : 0.35
    }
    
    private func percentage(_ item: TierData) -> Int {
        Int(Double(item.count) / Double(totalCount) * 100)
    }
    
    struct Tag: View {
        let icon: String
        let text: String
        
        var body: some View {
            HStack(spacing: 4) {
                Image(systemName: icon)
                Text(text)
            }
            .font(.system(size: 9, weight: .bold))
            .padding(.horizontal, 8)
            .padding(.vertical, 4)
            .background(Color(.systemGray6))
            .cornerRadius(4)
            .foregroundColor(.secondary)
        }
    }
}
