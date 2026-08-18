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

struct StorageOverviewChart: View {
    @EnvironmentObject var viewModel: AnalysisViewModel

    @State private var drawAmount: Double = 0.0

    var photoRatio: Double {
        viewModel.summary.totalLibrarySize > 0 ? Double(viewModel.summary.imageTotalSize) / Double(viewModel.summary.totalLibrarySize) : 0
    }

    var videoRatio: Double {
        viewModel.summary.totalLibrarySize > 0 ? Double(viewModel.summary.videoTotalSize) / Double(viewModel.summary.totalLibrarySize) : 0
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 20) {
            HStack(alignment: .lastTextBaseline) {
                Text("云端存储概览")
                    .font(.system(size: 16, weight: .bold))
                Spacer()
                Text("\(viewModel.summary.totalSize.diskSizeString) / \(viewModel.summary.totalLibrarySize.diskSizeString)")
                    .font(.system(size: 13, weight: .medium, design: .rounded))
                    .foregroundColor(.secondary)
            }

            // 重叠式动画进度条
            GeometryReader { geo in
                let width = geo.size.width

                ZStack(alignment: .leading) {
                    Capsule()
                        .fill(Color(.systemGray5))

                    Capsule()
                        .fill(Color(uiColor: .systemPurple))
                        .frame(width: width * (photoRatio + videoRatio) * drawAmount)

                    Capsule()
                        .fill(Color(uiColor: .systemBlue))
                        .frame(width: width * photoRatio * drawAmount)
                }
            }
            .frame(height: 10)

            HStack(spacing: 16) {
                StorageIndicator(color: Color(uiColor: .systemBlue), label: "照片", percent: photoRatio)
                StorageIndicator(color: Color(uiColor: .systemPurple), label: "视频", percent: videoRatio)
            }
        }
        .padding(20)
        .background(Color(.secondarySystemGroupedBackground))
        .cornerRadius(24)
        .padding(.horizontal)
        .onAppear {
            withAnimation(.spring(response: 0.8, dampingFraction: 0.75)) {
                drawAmount = 1.0
            }
        }
        .onChange(of: photoRatio) { _, _ in
            withAnimation(.spring()) {
                drawAmount = 2.0
            }
        }
    }

    struct StorageIndicator: View {
        let color: Color
        let label: String
        let percent: Double

        var body: some View {
            HStack(spacing: 5) {
                Circle()
                    .fill(color)
                    .frame(width: 7, height: 7)
                Text(label)
                    .font(.system(size: 12))
                    .foregroundColor(.secondary)
                Text(String(format: "%.0f%%", percent * 100))
                    .font(.system(size: 12, weight: .bold, design: .rounded))
            }
        }
    }
}
