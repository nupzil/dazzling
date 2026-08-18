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

import Kingfisher
import SwiftUI

struct AlbumListView: View {
    @ObservedObject var viewModel: AlbumListViewModel

    var body: some View {
        ZStack {
            content

            if viewModel.isLoading && !viewModel.hasAlbums {
                ProgressView()
                    .controlSize(.large)
            }
        }
        .background(Color(.systemGroupedBackground))
        .sheet(item: $viewModel.editorState) { state in
            AlbumEditorSheet(
                state: state,
                onNameChange: { viewModel.updateEditor(name: $0) },
                onDescriptionChange: { viewModel.updateEditor(description: $0) },
                onCancel: viewModel.dismissEditor,
                onSubmit: viewModel.submitEditor
            )
            .presentationDetents([.height(320)])
        }
        .sheet(item: $viewModel.mergeState) { state in
            AlbumMergePickerSheet(
                state: state,
                albums: viewModel.candidateAlbums(for: state),
                onCancel: viewModel.dismissMerge,
                onSelect: viewModel.confirmMerge(targetID:)
            )
            .presentationDetents([.medium, .large])
        }
        .alert(item: $viewModel.deleteConfirmation) { state in
            Alert(
                title: Text(state.title),
                message: Text(state.message),
                primaryButton: .destructive(Text("删除")) {
                    viewModel.confirmDelete()
                },
                secondaryButton: .cancel {
                    viewModel.dismissDeleteConfirmation()
                }
            )
        }
    }

    @ViewBuilder
    private var content: some View {
        if !viewModel.hasAlbums && !viewModel.isLoading {
            ContentUnavailableView(
                "还没有相册",
                systemImage: "rectangle.stack",
                description: Text("点击右上角新增后，就可以在这里统一管理所有相册。")
            )
        } else if viewModel.displayedAlbums.isEmpty {
            ContentUnavailableView.search(text: viewModel.searchText)
        } else {
            List {
                ForEach(viewModel.displayedAlbums) { album in
                    AlbumRow(
                        album: album,
                        isPinned: viewModel.isPinned(album),
                        isEditing: viewModel.isEditing,
                        isSelected: viewModel.isSelected(album),
                        onTap: { viewModel.openAlbum(album) }
                    )
                    .listRowInsets(EdgeInsets(top: 6, leading: 16, bottom: 6, trailing: 16))
                    .listRowBackground(Color.clear)
                    .applyIf(!viewModel.isEditing) { row in
                        row.swipeActions(edge: .leading, allowsFullSwipe: false) {
                            Button {
                                viewModel.togglePin(for: album)
                            } label: {
                                Label(viewModel.isPinned(album) ? "取消置顶" : "置顶", systemImage: viewModel.isPinned(album) ? "pin.slash" : "pin")
                            }
                            .tint(.orange)
                        }
                    }
                    .applyIf(!viewModel.isEditing) { row in
                        row.swipeActions(edge: .trailing, allowsFullSwipe: false) {
                            Button {
                                viewModel.requestEdit(album)
                            } label: {
                                Label("编辑", systemImage: "pencil")
                            }
                            .tint(.blue)
                        }
                    }
                    .applyIf(!viewModel.isEditing) { row in
                        row.contextMenu {
                            Button("编辑", systemImage: "pencil") {
                                viewModel.requestEdit(album)
                            }
                            Button("合并至", systemImage: "arrow.triangle.merge") {
                                viewModel.requestMergeInto(album)
                            }
                            Button("删除", systemImage: "trash", role: .destructive) {
                                viewModel.requestDelete(album)
                            }
                        }
                    }
                }
            }
            .listStyle(.plain)
            .scrollContentBackground(.hidden)
        }
    }
}



private struct AlbumRow: View {
    let album: GroupEntity
    let isPinned: Bool
    let isEditing: Bool
    let isSelected: Bool
    let onTap: () -> Void

    var body: some View {
        Button(action: onTap) {
            HStack(spacing: 14) {
                if isEditing {
                    Image(systemName: isSelected ? "checkmark.circle.fill" : "circle")
                        .font(.system(size: 20, weight: .medium))
                        .foregroundColor(isSelected ? .accentColor : Color(.systemGray3))
                }

                AlbumCoverView(album: album, isPinned: isPinned)

                VStack(alignment: .leading, spacing: 6) {
                    HStack(spacing: 6) {
                        Text(album.name)
                            .font(.body.weight(.semibold))
                            .foregroundColor(.primary)
                            .lineLimit(1)

                        if isPinned && !isEditing {
                            Text("置顶")
                                .font(.caption2.weight(.semibold))
                                .foregroundColor(.orange)
                                .padding(.horizontal, 6)
                                .padding(.vertical, 2)
                                .background(Color.orange.opacity(0.12))
                                .clipShape(Capsule())
                        }
                    }

                    if !album.description.isEmpty {
                        Text(album.description)
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                            .lineLimit(2)
                    }

                    Text("\(album.mediaCount) 项")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                }

                Spacer(minLength: 12)

                if !isEditing {
                    Image(systemName: "chevron.right")
                        .font(.system(size: 12, weight: .bold))
                        .foregroundColor(Color(.tertiaryLabel))
                }
            }
            .padding(12)
            .background(Color(.secondarySystemGroupedBackground))
            .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

private struct AlbumCoverView: View {
    let album: GroupEntity
    let isPinned: Bool

    var body: some View {
        ZStack(alignment: .topTrailing) {
            ZStack {
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .fill(
                        LinearGradient(
                            colors: [Color(.systemGray5), Color(.systemGray4)],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        )
                    )

                if let url = album.coverURL {
                    KFImage(url)
                        .loadDiskFileSynchronously()
                        .cacheMemoryOnly()
                        .fade(duration: 0.2)
                        .resizable()
                        .aspectRatio(contentMode: .fill)
                } else {
                    Image(systemName: "photo.stack")
                        .font(.system(size: 24, weight: .medium))
                        .foregroundColor(.secondary)
                }
            }
            .frame(width: 68, height: 68)
            .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))

            if isPinned {
                Image(systemName: "pin.fill")
                    .font(.system(size: 10, weight: .bold))
                    .foregroundColor(.white)
                    .padding(6)
                    .background(Color.orange)
                    .clipShape(Circle())
                    .offset(x: 6, y: -6)
            }
        }
    }
}

private struct AlbumEditorSheet: View {
    let state: AlbumEditorState
    let onNameChange: (String) -> Void
    let onDescriptionChange: (String) -> Void
    let onCancel: () -> Void
    let onSubmit: () -> Void

    @State private var draftName: String
    @State private var draftDescription: String
    @FocusState private var isNameFocused: Bool

    init(
        state: AlbumEditorState,
        onNameChange: @escaping (String) -> Void,
        onDescriptionChange: @escaping (String) -> Void,
        onCancel: @escaping () -> Void,
        onSubmit: @escaping () -> Void
    ) {
        self.state = state
        self.onNameChange = onNameChange
        self.onDescriptionChange = onDescriptionChange
        self.onCancel = onCancel
        self.onSubmit = onSubmit
        _draftName = State(initialValue: state.name)
        _draftDescription = State(initialValue: state.description)
    }

    var body: some View {
        NavigationStack {
            VStack(alignment: .leading, spacing: 16) {
                TextField("输入相册名", text: $draftName)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                    .padding(.horizontal, 14)
                    .padding(.vertical, 12)
                    .background(Color(.secondarySystemGroupedBackground))
                    .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
                    .focused($isNameFocused)
                    .onChange(of: draftName) { _, newValue in
                        onNameChange(newValue)
                    }

                TextField("描述（可选）", text: $draftDescription, axis: .vertical)
                    .lineLimit(3...5)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                    .padding(.horizontal, 14)
                    .padding(.vertical, 12)
                    .background(Color(.secondarySystemGroupedBackground))
                    .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
                    .onChange(of: draftDescription) { _, newValue in
                        onDescriptionChange(newValue)
                    }

                Text(state.validationMessage ?? "相册名最多 40 个字符，描述最多 140 个字符。")
                    .font(.footnote)
                    .foregroundColor(state.validationMessage == nil ? .secondary : .red)

                Spacer()
            }
            .padding(20)
            .navigationTitle(state.title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("取消", action: onCancel)
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button(state.confirmTitle, action: onSubmit)
                        .disabled(state.isSubmitting)
                }
            }
        }
        .interactiveDismissDisabled(state.isSubmitting)
        .onAppear {
            isNameFocused = true
            onNameChange(draftName)
            onDescriptionChange(draftDescription)
        }
        .onChange(of: state.name) { _, newValue in
            if draftName != newValue {
                draftName = newValue
            }
        }
        .onChange(of: state.description) { _, newValue in
            if draftDescription != newValue {
                draftDescription = newValue
            }
        }
    }
}

private struct AlbumMergePickerSheet: View {
    let state: AlbumMergeState
    let albums: [GroupEntity]
    let onCancel: () -> Void
    let onSelect: (Int64) -> Void

    var body: some View {
        NavigationStack {
            List(albums) { album in
                Button {
                    onSelect(album.id)
                } label: {
                    HStack(spacing: 14) {
                        AlbumCoverView(album: album, isPinned: false)
                        VStack(alignment: .leading, spacing: 4) {
                            Text(album.name)
                                .font(.body.weight(.medium))
                                .foregroundColor(.primary)
                            if !album.description.isEmpty {
                                Text(album.description)
                                    .font(.subheadline)
                                    .foregroundColor(.secondary)
                                    .lineLimit(1)
                            }
                            Text("\(album.mediaCount) 项")
                                .font(.footnote)
                                .foregroundColor(.secondary)
                        }
                        Spacer()
                        Image(systemName: "chevron.right")
                            .font(.system(size: 12, weight: .bold))
                            .foregroundColor(Color(.tertiaryLabel))
                    }
                    .padding(.vertical, 4)
                }
                .buttonStyle(.plain)
            }
            .listStyle(.insetGrouped)
            .navigationTitle(state.title)
            .navigationBarTitleDisplayMode(.inline)
            .safeAreaInset(edge: .top) {
                Text(state.message)
                    .font(.footnote)
                    .foregroundColor(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(.horizontal, 20)
                    .padding(.vertical, 8)
                    .background(Color(.systemGroupedBackground))
            }
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("取消", action: onCancel)
                }
            }
        }
    }
}
