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

struct SearchResultSection: View {
    @EnvironmentObject var vm: ExploreViewModel

    var body: some View {
        ScrollView {
            Group {
                switch vm.searchState {
                case .loading where !vm.keyword.isEmpty:
                    ProgressView().padding(.top, 50)

                case .empty:
                    ContentUnavailableView.search

                case .error:
                    ContentUnavailableView(
                        "搜索失败",
                        systemImage: "wifi.exclamationmark"
                    )

                case .loaded:
                    SearchResultList()

                default:
                    EmptyView()
                }
            }
        }
    }
}

struct SearchResultList: View {
    @EnvironmentObject var vm: ExploreViewModel

    var body: some View {
        LazyVStack(alignment: .leading, spacing: 16) {
            ForEach(vm.searchResults.data) { item in
                SearchResultCard(item: item)
            }
        }
        .padding(.horizontal)
        .padding(.top, 8)
    }
}

private func highlight(text: String, keywords: [String], isTag: Bool = true) -> AttributedString {
    var attributed = AttributedString(text)

    // 基础样式：Telegram 风格的 Tag 通常是蓝色的
    if isTag {
        attributed.foregroundColor = .accentColor
    }

    guard !keywords.isEmpty else { return attributed }

    let lowerText = text.lowercased()
    for keyword in keywords {
        let lowerKeyword = keyword.lowercased()
        guard !lowerKeyword.isEmpty else { continue }

        var searchRange = lowerText.startIndex..<lowerText.endIndex
        while let range = lowerText.range(of: lowerKeyword, options: [], range: searchRange) {
            if let attributedRange = Range(range, in: attributed) {
                // 高亮效果：背景色 + 文字颜色反转或加深
                attributed[attributedRange].backgroundColor = Color.accentColor.opacity(0.3)
                attributed[attributedRange].foregroundColor = .accentColor // 或者保持原色，看背景深度
                attributed[attributedRange].underlineStyle = .none // 确保没有下划线

                // 如果需要加粗高亮部分
                attributed[attributedRange].font = .system(size: 13, weight: .bold)
            }
            searchRange = range.upperBound..<lowerText.endIndex
        }
    }

    return attributed
}

private struct SearchResultCard: View {
    let item: MediaEntity
    @EnvironmentObject var vm: ExploreViewModel

    var body: some View {
        ExploreMediaContextMenuContainer(item: item) {
            VStack(alignment: .leading, spacing: 0) {
                ZStack(alignment: .bottomTrailing) {
                    KFImage(item.coverURL)
                        .resizable()
                        .cacheOriginalImage()
                        .placeholder {
                            Image(blurHash: item.blurhash)
                                .resizable()
                                .aspectRatio(contentMode: .fill)
                        }
                        .fade(duration: 0.25)
                        .aspectRatio(contentMode: .fill)
                        .frame(maxHeight: UIScreen.main.bounds.height * 0.3)
                        

                    if item.aspectRatio > 2.0 {
                        Text("LONG")
                            .font(.system(size: 8, weight: .black))
                            .padding(.horizontal, 4)
                            .padding(.vertical, 2)
                            .background(.black.opacity(0.4))
                            .foregroundColor(.white)
                            .cornerRadius(3)
                            .padding(6)
                    }

                    if item.type.isVideo {
                        Text(item.durationText)
                            .font(.system(size: 11, weight: .semibold, design: .rounded))
                            .foregroundColor(.white)
                            .shadow(color: .black.opacity(0.4), radius: 2, x: 0, y: 1)
                            .padding(8)
                    }
                }

                VStack(alignment: .trailing, spacing: 4) {
                    FlowLayout(spacing: 4) {
                        ForEach(item.tags.prefix(2)) { tag in
                            let text = "#" + tag.name
                            Text(highlight(text: text, keywords: [vm.keyword], isTag: true))
                                .font(.system(size: 14, design: .rounded))

                        }
                    }

                    Text(highlight(text: item.description, keywords: [vm.keyword], isTag: false))
                        .font(.headline)
                }
                .padding(12)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(Color(uiColor: .secondarySystemGroupedBackground))
            }
            .frame(maxWidth: UIScreen.main.bounds.width * 0.75)
            .cornerRadius(16)
            .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
            .contentShape(.contextMenuPreview, RoundedRectangle(cornerRadius: 16))
            
        }
    }
}
