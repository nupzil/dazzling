//
//  Created by Nupzil on 2026/4/5.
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

struct CollectionRowItem: Identifiable {
    let id = UUID()
    let title: String
    let entry: CollectionEntry
    var count: Int? = nil
    var iconName: String? = nil
    var iconColor: Color = .blue
    var coverImageURL: URL? = nil
    var coverPlaceholder: String = "photo.on.rectangle"
}


struct LibraryHubView: View {
    @ObservedObject var vm: LibraryHubViewModel

    var body: some View {
        ScrollView(showsIndicators: false) {
            VStack(spacing: 28) {
                LibrarySystemCollectionsSection(items: vm.smartItems) { item in
                    vm.didSelect(item.entry)
                }

                LibraryAlbumsSection(
                    items: vm.albumItems,
                    onSelect: { vm.didSelect($0.entry) },
                    onShowAll: vm.navigateToAlbumList
                )

                LibraryTagsSection(
                    items: vm.tagItems,
                    onSelect: { vm.didSelect($0.entry) },
                    onShowAll: vm.navigateToTagList
                )
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 20)
        }
        .background(Color(.systemGroupedBackground))
        .navigationTitle("资源库")
    }
}

private struct LibrarySystemCollectionsSection: View {
    let items: [CollectionRowItem]
    let onSelect: (CollectionRowItem) -> Void

    var body: some View {
        LibrarySectionContainer {
            VStack(spacing: 0) {
                ForEach(Array(items.enumerated()), id: \.element.id) { index, item in
                    Button(action: { onSelect(item) }) {
                        LibrarySystemRow(item: item)
                    }
                    .buttonStyle(.plain)

                    if index < items.count - 1 {
                        Divider()
                            .padding(.leading, 58)
                    }
                }
            }
        }
    }
}

private struct LibraryAlbumsSection: View {
    let items: [CollectionRowItem]
    let onSelect: (CollectionRowItem) -> Void
    let onShowAll: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            LibrarySectionHeader(
                title: "相册",
                subtitle: items.isEmpty ? "按相册快速浏览内容" : "最近整理的内容入口",
                action: onShowAll
            )

            if items.isEmpty {
                LibraryEmptyStateCard(
                    icon: "rectangle.stack.badge.plus",
                    title: "还没有相册",
                    message: "你可以先去相册列表创建和整理分组，这里会展示更常用的入口。",
                    actionTitle: "前往相册列表",
                    action: onShowAll
                )
            } else {
                GeometryReader { proxy in
                    let sectionWidth = proxy.size.width

                    Group {
                        switch items.count {
                        case 1:
                            LibraryAlbumFeatureCard(
                                item: items[0],
                                size: CGSize(width: sectionWidth, height: 168),
                                action: { onSelect(items[0]) }
                            )
                        case 2:
                            HStack(spacing: 12) {
                                ForEach(items) { item in
                                    LibraryAlbumFeatureCard(
                                        item: item,
                                        size: CGSize(width: (sectionWidth - 12) / 2, height: 168),
                                        action: { onSelect(item) }
                                    )
                                }
                            }
                        case 3:
                            HStack(spacing: 12) {
                                LibraryAlbumFeatureCard(
                                    item: items[0],
                                    size: CGSize(width: sectionWidth * 0.56, height: 228),
                                    action: { onSelect(items[0]) }
                                )

                                VStack(spacing: 12) {
                                    ForEach(Array(items.dropFirst()), id: \.id) { item in
                                        LibraryAlbumFeatureCard(
                                            item: item,
                                            size: CGSize(width: sectionWidth * 0.44 - 12, height: 108),
                                            action: { onSelect(item) }
                                        )
                                    }
                                }
                            }
                        default:
                            LibraryAlbumCarousel(
                                items: items,
                                sectionWidth: sectionWidth,
                                onSelect: onSelect
                            )
                        }
                    }
                }
                .frame(height: items.count == 3 ? 228 : 168)
            }
        }
    }
}

private struct LibraryAlbumCarousel: View {
    let items: [CollectionRowItem]
    let sectionWidth: CGFloat
    let onSelect: (CollectionRowItem) -> Void

    private var pages: [[CollectionRowItem]] {
        items.chunked(into: 4)
    }

    private var pageWidth: CGFloat {
        max(sectionWidth - 28, 260)
    }

    private var cardWidth: CGFloat {
        (pageWidth - 12) / 2
    }

    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(alignment: .top, spacing: 14) {
                ForEach(Array(pages.enumerated()), id: \.offset) { _, page in
                    LazyVGrid(
                        columns: [
                            GridItem(.fixed(cardWidth), spacing: 12),
                            GridItem(.fixed(cardWidth), spacing: 12)
                        ],
                        alignment: .leading,
                        spacing: 12
                    ) {
                        ForEach(page) { item in
                            LibraryAlbumFeatureCard(
                                item: item,
                                size: CGSize(width: cardWidth, height: 108),
                                action: { onSelect(item) }
                            )
                        }
                    }
                    .frame(width: pageWidth, alignment: .leading)
                }
            }
            .scrollTargetLayout()
            .padding(.horizontal, 2)
        }
        .scrollTargetBehavior(.viewAligned)
        .contentMargins(.horizontal, 0, for: .scrollContent)
    }
}

private struct LibraryTagsSection: View {
    let items: [CollectionRowItem]
    let onSelect: (CollectionRowItem) -> Void
    let onShowAll: () -> Void

    private let columns = [
        GridItem(.flexible(), spacing: 12),
        GridItem(.flexible(), spacing: 12)
    ]

    private var visibleItems: [CollectionRowItem] {
        Array(items.prefix(9))
    }

    private var shouldShowMore: Bool {
        items.count > 9
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            LibrarySectionHeader(
                title: "标签",
                subtitle: items.isEmpty ? "用标签补充更细的分类" : "常用标签和快速筛选",
                action: onShowAll
            )

            if items.isEmpty {
                LibraryEmptyStateCard(
                    icon: "tag.slash",
                    title: "还没有标签",
                    message: "标签更适合做轻量分类。你可以先去标签列表创建，回来这里就能快速进入。",
                    actionTitle: "前往标签列表",
                    action: onShowAll
                )
            } else {
                LazyVGrid(columns: columns, spacing: 12) {
                    ForEach(visibleItems) { item in
                        Button(action: { onSelect(item) }) {
                            LibraryTagTile(item: item)
                        }
                        .buttonStyle(.plain)
                    }

                    if shouldShowMore {
                        Button(action: onShowAll) {
                            LibraryTagMoreTile(total: items.count)
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
        }
    }
}

private struct LibrarySectionContainer<Content: View>: View {
    let content: Content

    init(@ViewBuilder content: () -> Content) {
        self.content = content()
    }

    var body: some View {
        content
            .background(Color(.secondarySystemGroupedBackground))
            .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
    }
}

private struct LibrarySectionHeader: View {
    let title: String
    let subtitle: String
    let action: () -> Void

    var body: some View {
        HStack(alignment: .firstTextBaseline) {
            VStack(alignment: .leading, spacing: 4) {
                Text(title)
                    .font(.title3.weight(.semibold))
                    .foregroundColor(.primary)

                Text(subtitle)
                    .font(.subheadline)
                    .foregroundColor(.secondary)
            }

            Spacer(minLength: 12)

            Button(action: action) {
                HStack(spacing: 4) {
                    Text("全部")
                    Image(systemName: "chevron.right")
                        .font(.system(size: 11, weight: .bold))
                }
                .font(.subheadline.weight(.medium))
                .foregroundColor(.secondary)
            }
            .buttonStyle(.plain)
        }
    }
}

private struct LibrarySystemRow: View {
    let item: CollectionRowItem

    var body: some View {
        HStack(spacing: 14) {
            ZStack {
                RoundedRectangle(cornerRadius: 11, style: .continuous)
                    .fill(item.iconColor.opacity(0.12))
                    .frame(width: 36, height: 36)

                Image(systemName: item.iconName ?? "folder")
                    .font(.system(size: 17, weight: .semibold))
                    .foregroundColor(item.iconColor)
            }

            Text(item.title)
                .font(.body)
                .foregroundColor(.primary)

            Spacer()

            if let count = item.count {
                Text("\(count)")
                    .font(.subheadline)
                    .foregroundColor(.secondary)
            }

            Image(systemName: "chevron.right")
                .font(.system(size: 12, weight: .bold))
                .foregroundColor(Color(.tertiaryLabel))
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 11)
        .contentShape(Rectangle())
    }
}

private struct LibraryAlbumFeatureCard: View {
    let item: CollectionRowItem
    let size: CGSize
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            ZStack(alignment: .bottomLeading) {
                LibraryAlbumArtwork(item: item)

                LinearGradient(
                    colors: [.black.opacity(0.02), .black.opacity(0.52)],
                    startPoint: .top,
                    endPoint: .bottom
                )

                VStack(alignment: .leading, spacing: 4) {
                    Text(item.title)
                        .font(.headline)
                        .foregroundColor(.white)
                        .lineLimit(1)

                    Text(item.countText)
                        .font(.subheadline)
                        .foregroundColor(.white.opacity(0.88))
                }
                .padding(14)
            }
            .frame(width: size.width, height: size.height)
            .clipShape(RoundedRectangle(cornerRadius: 20, style: .continuous))
            .overlay(alignment: .topTrailing) {
                Image(systemName: "arrow.up.right")
                    .font(.system(size: 12, weight: .bold))
                    .foregroundColor(.white.opacity(0.88))
                    .padding(12)
            }
        }
        .buttonStyle(.plain)
    }
}

private struct LibraryAlbumArtwork: View {
    let item: CollectionRowItem

    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 20, style: .continuous)
                .fill(
                    LinearGradient(
                        colors: [
                            Color(.systemGray5),
                            Color(.systemGray4)
                        ],
                        startPoint: .topLeading,
                        endPoint: .bottomTrailing
                    )
                )

            if let url = item.coverImageURL {
                KFImage(url)
                    .loadDiskFileSynchronously()
                    .cacheMemoryOnly()
                    .fade(duration: 0.2)
                    .resizable()
                    .aspectRatio(contentMode: .fill)
            } else {
                VStack(spacing: 10) {
                    Image(systemName: item.coverPlaceholder)
                        .font(.system(size: 24, weight: .medium))
                        .foregroundColor(.secondary)

                    Text(item.countText)
                        .font(.caption.weight(.medium))
                        .foregroundColor(.secondary)
                }
            }
        }
        .clipped()
    }
}

private struct LibraryTagTile: View {
    let item: CollectionRowItem

    var body: some View {
        HStack(spacing: 10) {
            Image(systemName: "number")
                .font(.system(size: 12, weight: .bold))
                .foregroundColor(.secondary)
                .frame(width: 20, height: 20)
                .background(Color(.systemGray5))
                .clipShape(Circle())

            Text(item.title)
                .font(.subheadline)
                .foregroundColor(.primary)
                .lineLimit(1)

            Spacer(minLength: 8)

            if let count = item.count {
                Text("\(count)")
                    .font(.caption.weight(.semibold))
                    .foregroundColor(.secondary)
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 14)
        .background(Color(.secondarySystemGroupedBackground))
        .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
    }
}

private struct LibraryTagMoreTile: View {
    let total: Int

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Text("更多标签")
                    .font(.subheadline.weight(.semibold))
                    .foregroundColor(.primary)

                Spacer()

                Image(systemName: "ellipsis")
                    .font(.system(size: 14, weight: .bold))
                    .foregroundColor(.secondary)
            }

            Text("共 \(total) 项")
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity, minHeight: 72, alignment: .leading)
        .padding(.horizontal, 12)
        .padding(.vertical, 14)
        .background(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .fill(Color(.tertiarySystemGroupedBackground))
        )
        .overlay {
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .stroke(Color(.separator).opacity(0.25), lineWidth: 1)
        }
    }
}

private struct LibraryEmptyStateCard: View {
    let icon: String
    let title: String
    let message: String
    let actionTitle: String
    let action: () -> Void

    var body: some View {
        VStack(spacing: 14) {
            ZStack {
                Circle()
                    .fill(Color.accentColor.opacity(0.12))
                    .frame(width: 56, height: 56)

                Image(systemName: icon)
                    .font(.system(size: 24, weight: .semibold))
                    .foregroundColor(.accentColor)
            }

            VStack(spacing: 6) {
                Text(title)
                    .font(.headline)
                    .foregroundColor(.primary)

                Text(message)
                    .font(.subheadline)
                    .foregroundColor(.secondary)
                    .multilineTextAlignment(.center)
                    .fixedSize(horizontal: false, vertical: true)
            }

            Button(action: action) {
                Text(actionTitle)
                    .font(.subheadline.weight(.semibold))
                    .foregroundColor(.accentColor)
                    .padding(.horizontal, 14)
                    .padding(.vertical, 10)
                    .background(Color.accentColor.opacity(0.1))
                    .clipShape(Capsule())
            }
            .buttonStyle(.plain)
        }
        .frame(maxWidth: .infinity)
        .padding(.horizontal, 20)
        .padding(.vertical, 24)
        .background(Color(.secondarySystemGroupedBackground))
        .clipShape(RoundedRectangle(cornerRadius: 20, style: .continuous))
    }
}

private extension CollectionRowItem {
    var countText: String {
        guard let count else { return "未统计" }
        return "\(count) 项"
    }
}

private extension Array {
    func chunked(into size: Int) -> [[Element]] {
        guard size > 0 else { return [] }

        return stride(from: 0, to: count, by: size).map { index in
            Array(self[index ..< Swift.min(index + size, count)])
        }
    }
}
