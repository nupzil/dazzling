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

struct DiscoverySection: View {
    @EnvironmentObject var vm: ExploreViewModel

    var isLoading: Bool {
        if case .loading = vm.discoveryState { return true }
        return false
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack(alignment: .center) {
                VStack(alignment: .leading, spacing: 2) {
                    Text("继续探索")
                        .font(.system(.title3, design: .rounded).weight(.semibold))

                    Text("也许下一眼就是你喜欢的内容")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                Spacer()

                Button {
                    Task {
                        UIImpactFeedbackGenerator(style: .light).impactOccurred()
                        await vm.refreshDiscovery()
                    }
                } label: {
                    Image(systemName: "arrow.2.circlepath")
                        .font(.system(size: 16, weight: .semibold))
                        .rotationEffect(.degrees(isLoading ? 360 : 0))
                        .animation(
                            isLoading
                                ? .linear(duration: 0.8).repeatForever(autoreverses: false)
                                : .default,
                            value: isLoading
                        )
                        .padding(10)
                        .background(Color(.secondarySystemBackground))
                        .clipShape(Circle())
                }
                .buttonStyle(.plain)
                .disabled(isLoading)
                .opacity(isLoading ? 0.6 : 1)
            }
            .padding(.horizontal, 8)

            Group {
                switch vm.discoveryState {
                case .idle, .loading:
                    VStack(spacing: 12) {
                        ForEach(0 ..< 3, id: \.self) { _ in
                            RoundedRectangle(cornerRadius: 12)
                                .fill(Color.gray.opacity(0.2))
                                .frame(height: 120)
                                .redacted(reason: .placeholder)
                        }
                    }

                case .empty:
                    HStack(spacing: 8) {
                        Image(systemName: "tray")
                            .font(.caption)
                        Text("暂无内容")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 16)

                case .loaded:
                    DiscoveryList()

                case .error(let error):
                    HStack(spacing: 12) {
                        Image(systemName: "exclamationmark.triangle")
                            .font(.caption)
                        Text("加载失败: \(error.localizedDescription)")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    .padding(.vertical, 16)
                }
            }
        }
        .padding(.horizontal, 8)
    }
}

struct DiscoveryList: View {
    @EnvironmentObject var vm: ExploreViewModel

    var isLoading: Bool {
        if case .loading = vm.discoveryState { return true }
        return false
    }

    var body: some View {
        MasonryLayout(columns: 2, spacing: 12) {
            ForEach(vm.discoveryItems.data) { item in
                DiscoveryCardView(item: item)
                    .scrollTransition(.animated) { content, phase in
                        content
                            .opacity(phase.isIdentity ? 1 : 0.5)
                            .scaleEffect(phase.isIdentity ? 1 : 0.92)
                            .blur(radius: phase.isIdentity ? 0 : 3)
                    }
            }
        }
    }
}

struct DiscoveryCardView: View {
    let item: MediaEntity
    @EnvironmentObject var vm: ExploreViewModel

    var body: some View {
        ExploreMediaContextMenuContainer(item: item){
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
                    .frame(minWidth: 0, maxWidth: .infinity)
                    .clipped()
                    .cornerRadius(12)
                    .overlay(
                        RoundedRectangle(cornerRadius: 12)
                            .stroke(Color.primary.opacity(0.06), lineWidth: 0.5)
                    )
                
                VStack(alignment: .trailing, spacing: 4) {
                    if item.aspectRatio > 2.0 {
                        Text("LONG")
                            .font(.system(size: 8, weight: .black))
                            .padding(.horizontal, 4)
                            .padding(.vertical, 2)
                            .background(.black.opacity(0.4))
                            .foregroundColor(.white)
                            .cornerRadius(3)
                    }
                    
                    if item.type.isVideo {
                        Text(item.durationText)
                            .font(.system(size: 11, weight: .semibold, design: .rounded))
                            .foregroundColor(.white)
                            .shadow(color: .black.opacity(0.4), radius: 2, x: 0, y: 1)
                    }
                }
                .padding(8)
            }
            .contentShape(.contextMenuPreview, RoundedRectangle(cornerRadius: 12))
        }
    }
}

