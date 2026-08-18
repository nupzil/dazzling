//
//  Created by Nupzil on 2026/4/8.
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

struct HashtagListView: View {
    @ObservedObject var viewModel: HashtagListViewModel

    var body: some View {
        ZStack {
            if !viewModel.hasTags {
                if viewModel.isLoading {
                    ProgressView().controlSize(.large).offset(y: -75)
                } else {
                    ContentUnavailableView("还没有标签", systemImage: "number", description: Text("点击右上角新增后，就可以在这里统一管理所有标签。"))
                        .offset(y: -75)
                }
            } else if viewModel.displayedTags.isEmpty && !viewModel.searchText.isEmpty {
                ContentUnavailableView.search(text: viewModel.searchText)
                    .offset(y: -75)
            } else {
                content
            }
        }
        .background(Color(.systemGroupedBackground))
        .alert(viewModel.deleteAlertTitle, isPresented: $viewModel.isShowingDeleteAlert) {
            Button("删除", role: .destructive) {
                viewModel.confirmDelete()
            }
            Button("取消", role: .cancel) {}
        } message: {
            Text(viewModel.deleteAlertMessage)
        }
    }

    private var content: some View {
        ScrollView {
            LazyVStack {
                ForEach(viewModel.displayedTags) { tag in
                    HashtagRow(
                        tag: tag,
                        isPinned: viewModel.isPinned(tag),
                        isEditing: viewModel.isEditing,
                        isSelected: viewModel.isSelected(tag),
                    )
                    .contentShape(.contextMenuPreview, RoundedRectangle(cornerRadius: 14))
                    .applyIf(!viewModel.isEditing) { row in
                        row.uiContextMenu(cornerRadius: 14) {
                            let isPinned = viewModel.isPinned(tag)

                            return UIMenu(title: "", children: [
                                UIAction(title: isPinned ? "取消置顶" : "置顶", image: UIImage(systemName: isPinned ? "pin.slash" : "pin")) { _ in
                                    viewModel.togglePin(for: tag)
                                },

                                UIAction(title: "重命名", image: UIImage(systemName: "pencil")) { _ in
                                    viewModel.didRequestEdit(tag)
                                },

                                UIAction(title: "合并至", image: UIImage(systemName: "arrow.triangle.merge")) { _ in
                                    viewModel.mergeInto(tag)
                                },

                                UIAction(title: "删除", image: UIImage(systemName: "trash"), attributes: .destructive) { _ in
                                    viewModel.delete(for: tag)
                                }
                            ])
                        }
                    }
                    .onTapGesture {
                        UISelectionFeedbackGenerator().selectionChanged()
                        viewModel.didSelectTag(tag)
                    }
                }
            }
            .padding(.top, 8)
            .padding(.horizontal)
        }
    }
}

private struct HashtagRow: View {
    let tag: HashtagEntity
    let isPinned: Bool
    let isEditing: Bool
    let isSelected: Bool

    var body: some View {
        HStack(spacing: 16) {
            ZStack {
                Circle()
                    .fill(Color.accentColor.opacity(0.1))
                    .frame(width: 36, height: 36)
                Image(systemName: "tag.fill")
                    .font(.system(size: 14))
                    .foregroundColor(.accentColor)
            }

            VStack(alignment: .leading, spacing: 2) {
                HStack(spacing: 6) {
                    if isPinned {
                        Image(systemName: "pin.fill")
                            .font(.system(size: 10))
                            .foregroundColor(.secondary)
                    }
                    Text(tag.name)
                        .font(.system(size: 16, weight: .semibold))
                }

                Text("\(tag.mediaCount) 个项目")
                    .font(.system(size: 12))
                    .foregroundColor(.secondary)
            }

            Spacer()

            if isEditing {
                Image(systemName: isSelected ? "checkmark.circle.fill" : "circle")
                    .font(.system(size: 22))
                    .foregroundColor(isSelected ? .accentColor : Color(.systemGray4))
                    .transition(.opacity.combined(with: .scale))
            } else {
                Image(systemName: "chevron.right")
                    .font(.system(size: 13, weight: .bold))
                    .foregroundColor(Color(.systemGray4))
            }
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 12)
        .background(
            RoundedRectangle(cornerRadius: 14)
                .fill(Color(.systemBackground))
                .shadow(color: isSelected ? Color.accentColor.opacity(0.15) : Color.black.opacity(0.03),
                        radius: isSelected ? 8 : 2, x: 0, y: 2)
        )
        .overlay(
            RoundedRectangle(cornerRadius: 14)
                .stroke(isSelected ? Color.accentColor.opacity(0.5) : Color.clear, lineWidth: 1.5)
        )

        .contentShape(Rectangle())
    }
}
