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

struct StorageTrendChart: View {
    let data: [StorageHistory]
    let themeColor: Color

    @State private var selectedMonth: String?
    @State private var selectedSize: Double?
    
    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            overlayInfo
            
            Chart {
                ForEach(data) { item in
                    AreaMark(
                        x: .value("月份", item.month),
                        y: .value("容量", item.sizeGB)
                    )
                    .foregroundStyle(self.gradientBackground)
                    .interpolationMethod(.catmullRom)
                    
                    LineMark(
                        x: .value("月份", item.month),
                        y: .value("容量", item.sizeGB)
                    )
                    .foregroundStyle(themeColor)
                    .lineStyle(StrokeStyle(lineWidth: 2.5))
                    .interpolationMethod(.catmullRom)
                    
                    if selectedMonth == item.month {
                        PointMark(
                            x: .value("月份", item.month),
                            y: .value("容量", item.sizeGB)
                        )
                        .symbolSize(75)
                        .foregroundStyle(themeColor)
                    }
                }
                
                if let selectedMonth {
                    RuleMark(x: .value("Selected", selectedMonth))
                        .foregroundStyle(
                            LinearGradient(
                                colors: [themeColor.opacity(0.5), themeColor.opacity(0.15)],
                                startPoint: .top,
                                endPoint: .bottom
                            )
                        )
                        .lineStyle(StrokeStyle(lineWidth: 1.5))
                }
            }
            .chartXAxis {
                AxisMarks {
                    AxisValueLabel()
                        .font(.system(size: 10))
                }
            }
            .chartYAxis {
                AxisMarks(position: .leading) { value in
                    AxisGridLine()
                        .foregroundStyle(Color(.systemGray6))
                    
                    AxisValueLabel {
                        if let v = value.as(Double.self) {
                            Text("\(Int(v)) GB")
                                .font(.system(size: 10, design: .rounded))
                        }
                    }
                }
            }
            .chartOverlay { proxy in
                GeometryReader { geo in
                    Rectangle()
                        .fill(.clear)
                        .contentShape(Rectangle())
                        .gesture(
                            DragGesture(minimumDistance: 0)
                                .onChanged { value in
                                    let plotFrame = proxy.plotFrame.map { geo[$0] } ?? .zero
                                    let x = value.location.x - plotFrame.origin.x
                                    
                                    if let month: String = proxy.value(atX: x) {
                                        selectedMonth = month
                                        selectedSize = data.first {
                                            $0.month == month
                                        }?.sizeGB
                                    }
                                }
                                .onEnded { _ in
                                    selectedMonth = nil
                                    selectedSize = nil
                                }
                        )
                }
            }
        }
    }
    
    // MARK: - 右上角信息
    
    private var overlayInfo: some View {
        HStack {
            Spacer()
            Group {
                if let selectedMonth, let selectedSize {
                    HStack(spacing: 4) {
                        Text("\(Int(selectedSize)) GB")
                            .font(.system(size: 13, weight: .bold, design: .rounded))
                            .foregroundColor(themeColor)
                        
                        Text(selectedMonth)
                            .font(.system(size: 11))
                            .foregroundColor(.secondary)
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
        }
        .animation(.easeOut(duration: 0.15), value: selectedMonth)
    }
    
    private var gradientBackground: LinearGradient {
        LinearGradient(
            colors: [themeColor.opacity(0.25), themeColor.opacity(0.0)],
            startPoint: .top,
            endPoint: .bottom
        )
    }
}
