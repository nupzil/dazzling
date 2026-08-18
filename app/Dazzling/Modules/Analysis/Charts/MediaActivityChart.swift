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

struct MediaActivityChart: View {
    let data: [MonthlyActivity]
    let themeColor: Color
    
    @State private var selectedMonth: String?
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            headerOverlay
            
            Chart {
                ForEach(data) { item in
                    
                    BarMark(
                        x: .value("月份", item.month),
                        y: .value("数量", item.total)
                    )
                    .foregroundStyle(themeColor.gradient)
                    .cornerRadius(2)
                    .opacity(opacity(for: item))
                }
            }
            .animation(.easeOut(duration: 0.12), value: selectedMonth)
            .chartYAxis {
                AxisMarks(position: .leading) { value in
                    AxisGridLine().foregroundStyle(Color(.systemGray6))
                    
                    AxisValueLabel {
                        if let count = value.as(Int.self) {
                            Text("\(count)")
                                .font(.system(size: 10))
                                .frame(width: 32, alignment: .trailing)
                        }
                    }
                }
            }
            .chartXAxis {
                AxisMarks {
                    AxisValueLabel()
                        .font(.system(size: 9))
                }
            }
            .chartOverlay { proxy in
                GeometryReader { geo in
                    Rectangle().fill(.clear).contentShape(Rectangle())
                        .gesture(
                            DragGesture(minimumDistance: 0)
                                .onChanged { value in
                                    let plotFrame = proxy.plotFrame.map { geo[$0] } ?? .zero
                                    let x = value.location.x - plotFrame.origin.x
                                    
                                    if let month: String = proxy.value(atX: x) {
                                        selectedMonth = month
                                    }
                                }
                                .onEnded { _ in
                                    selectedMonth = nil
                                }
                        )
                }
            }
        }
    }
    
    private var headerOverlay: some View {
        HStack {
            Spacer()
            
            Group {
                if let month = selectedMonth, let item = data.first(where: { $0.month == month }) {
                    HStack(spacing: 6) {
                        Text("\(item.total) 项")
                            .font(.system(size: 13, weight: .bold, design: .rounded))
                            .foregroundColor(themeColor)
                        
                        Text(month)
                            .font(.system(size: 11))
                            .foregroundColor(.secondary)
                        
                        Text("·")
                            .foregroundColor(.secondary)
                        
                        if item.photos > 0 {
                            HStack(spacing: 2) {
                                Text("图片")
                                Text("\(item.photos)")
                                    .foregroundColor(themeColor)
                            }
                        }
                        
                        if item.videos > 0 {
                            HStack(spacing: 2) {
                                Text("视频")
                                Text("\(item.videos)")
                                    .foregroundColor(themeColor)
                            }
                        }
                        
                        if item.photos == 0 && item.videos == 0 {
                            Text("新增 0 项")
                                .foregroundColor(.secondary)
                        }
                    }
                    
                } else {
                    HStack(spacing: 4) {
                        Text("+15%")
                            .font(.system(size: 13, weight: .bold, design: .rounded))
                            .foregroundColor(themeColor)
                        
                        Text("月均")
                            .font(.system(size: 11))
                            .foregroundColor(.secondary)
                    }
                }
            }
            .lineLimit(1)
            .font(.system(size: 11))
            .animation(.easeOut(duration: 0.12), value: selectedMonth)
        }
    }
    
    private func opacity(for item: MonthlyActivity) -> Double {
        guard let selectedMonth else { return 1.0 }
        return item.month == selectedMonth ? 1.0 : 0.6
    }
}
