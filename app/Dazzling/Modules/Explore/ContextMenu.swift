//
//  Created by Nupzil on 2026/4/20.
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

struct ExploreMediaContextMenuContainer<Content: View>: View {
    let content: Content
    let item: MediaEntity
    @EnvironmentObject var vm: ExploreViewModel

    init(item: MediaEntity, @ViewBuilder content: () -> Content) {
        self.item = item
        self.content = content()
    }

    var body: some View {
        content
            .contextMenu {
                // 1. 收藏按钮
                Button(action: {}) {
                    Label(item.isFavorite ? "取消收藏" : "收藏",
                          systemImage: item.isFavorite ? "heart.fill" : "heart")
                }

                // 2. 相似媒体
                Button(action: {}) {
                    Label("相似媒体", systemImage: "magnifyingglass")
                }

                // 3. 分享
                Button(action: {}) {
                    Label("分享", systemImage: "square.and.arrow.up")
                }
            } preview: {
                let previewWidth = UIScreen.main.bounds.width * 0.75
                KFImage(item.coverURL)
                    .resizable()
                    .cacheOriginalImage()
                    .placeholder {
                        Image(blurHash: item.blurhash)
                            .resizable()
                            .aspectRatio(contentMode: .fill)
                    }
                    .frame(width: previewWidth, height: previewWidth / item.aspectRatio)
                    .clipped()
            }
    }
}
