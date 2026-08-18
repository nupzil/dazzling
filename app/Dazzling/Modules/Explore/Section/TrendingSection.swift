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

import Kingfisher
import SwiftUI

struct TrendingSection: View {
    @EnvironmentObject var vm: ExploreViewModel

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                VStack(alignment: .leading, spacing: 2) {
                    Text("你的偏好")
                        .font(.system(.title3, design: .rounded).weight(.semibold))
                    Text("你似乎更喜欢这些内容")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                Spacer()
            }
            .padding(.horizontal, 8)

            Group {
                switch vm.trendingState {
                case .idle, .loading:
                    skeleton

                case .empty:
                    empty("还没有明显偏好")

                case .loaded:
                    TrendingList()

                case .error:
                    errorView
                }
            }
            .frame(height: 256)
        }
        .padding(.horizontal, 8)
    }

    var skeleton: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack {
                ForEach(0 ..< 3) { _ in
                    RoundedRectangle(cornerRadius: 16)
                        .fill(Color.gray.opacity(0.2))
                        .frame(width: 180, height: 140)
                        .redacted(reason: .placeholder)
                }
            }
        }
    }

    func empty(_ text: String) -> some View {
        Text(text)
            .font(.caption)
            .foregroundStyle(.secondary)
            .frame(maxWidth: .infinity)
            .padding(.vertical, 16)
    }

    var errorView: some View {
        Label("加载失败", systemImage: "exclamationmark.triangle")
            .font(.caption)
            .foregroundStyle(.secondary)
    }
}

private struct TrendingList: View {
    @EnvironmentObject var vm: ExploreViewModel
    private let cardHeight: CGFloat = 260
    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            LazyHStack(spacing: 8) {
                ForEach(vm.trendingItems.data) { item in
                    TrendingCard(item: item)
                }
            }
            .scrollTargetLayout()
        }
        .safeAreaPadding(.horizontal, 16)
        .scrollTargetBehavior(.viewAligned)
    }
}

private struct TrendingCard: View {
    let item: MediaEntity
    @EnvironmentObject var vm: ExploreViewModel

    var body: some View {
        ExploreMediaContextMenuContainer(item: item) {
            ZStack(alignment: .bottomTrailing) {
                KFImage(item.coverURL)
                    .resizable()
                    .cacheOriginalImage()
                    .placeholder {
                        Image(blurHash: item.blurhash)
                            .resizable()
                            .aspectRatio(contentMode: .fill)
                    }
                    .aspectRatio(contentMode: .fill)
                    .frame(width: UIScreen.main.bounds.width - 48)
                    

                if item.type.isVideo {
                    LinearGradient(
                        gradient: Gradient(colors: [.clear, .black.opacity(0.3)]),
                        startPoint: .top,
                        endPoint: .bottom
                    )
                    .frame(height: 60)

                    Text(item.durationText)
                        .font(.system(size: 11, weight: .semibold, design: .rounded))
                        .foregroundColor(.white)
                        .shadow(color: .black.opacity(0.4), radius: 2, x: 0, y: 1)
                        .padding(8)
                }
            }
            .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
            .clipped()
            .contentShape(.contextMenuPreview, RoundedRectangle(cornerRadius: 12))
            .onTapGesture {
                // 点击进入详情的逻辑
            }
        }
      
    }
}
