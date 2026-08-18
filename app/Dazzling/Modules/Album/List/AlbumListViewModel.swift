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

import Combine
import Foundation

protocol AlbumListViewModelNavigationDelegate: AnyObject {
    func viewModel(_ viewModel: AlbumListViewModel, didSelect entity: EntityRef)
}

enum AlbumListSortOption: String, CaseIterable {
    case count
    case name
    case latest

    var title: String {
        switch self {
        case .count:
            "项目数"
        case .name:
            "字母序"
        case .latest:
            "最近更新"
        }
    }
}

enum AlbumNameValidationResult: Equatable {
    case valid(normalizedName: String, normalizedDescription: String?)
    case invalid(message: String)

    var message: String? {
        switch self {
        case .valid:
            nil
        case .invalid(let message):
            message
        }
    }
}

struct AlbumEditorState: Identifiable, Equatable {
    enum Mode: Equatable {
        case create
        case edit(GroupEntity)
    }

    let id = UUID()
    let mode: Mode
    var name: String
    var description: String
    var validationMessage: String?
    var isSubmitting = false

    var title: String {
        switch mode {
        case .create:
            "新建相册"
        case .edit:
            "编辑相册"
        }
    }

    var confirmTitle: String {
        switch mode {
        case .create:
            "创建"
        case .edit:
            "保存"
        }
    }
}

struct AlbumDeleteConfirmationState: Identifiable, Equatable {
    let id = UUID()
    let groupIDs: [Int64]
    let title: String
    let message: String
}

struct AlbumMergeState: Identifiable, Equatable {
    enum Mode: Equatable {
        case mergeSelection
        case mergeSingle(source: GroupEntity)
    }

    let id = UUID()
    let mode: Mode
    let sourceIDs: [Int64]
    let candidateIDs: [Int64]
    let title: String
    let message: String
}


final class AlbumListViewModel: ObservableObject {
    private let groupUseCase: GroupUseCase
    private var refreshTask: Task<Void, Never>?

    weak var navigationDelegate: AlbumListViewModelNavigationDelegate?

    @Published private(set) var allAlbums: [GroupEntity] = []
    @Published var searchText = ""
    @Published var sortOption: AlbumListSortOption = .latest
    @Published var isEditing = false
    @Published private(set) var selectedAlbumIDs: Set<Int64> = []
    @Published private(set) var pinnedAlbumIDs: Set<Int64> = []
    @Published private(set) var isLoading = false
    @Published var editorState: AlbumEditorState?
    @Published var deleteConfirmation: AlbumDeleteConfirmationState?
    @Published var mergeState: AlbumMergeState?

    init(groupUseCase: GroupUseCase = AppContainer.shared.groupUseCase) {
        self.groupUseCase = groupUseCase
    }

    deinit {
        refreshTask?.cancel()
    }

    var displayedAlbums: [GroupEntity] {
        let keyword = searchText.trimmingCharacters(in: .whitespacesAndNewlines)
        let filtered = allAlbums.filter { album in
            keyword.isEmpty
                || album.name.localizedCaseInsensitiveContains(keyword)
                || album.description.localizedCaseInsensitiveContains(keyword)
        }

        let pinned = filtered.filter { pinnedAlbumIDs.contains($0.id) }
        let regular = filtered.filter { !pinnedAlbumIDs.contains($0.id) }
        return sort(pinned) + sort(regular)
    }

    var hasAlbums: Bool {
        !allAlbums.isEmpty
    }

    var selectedCount: Int {
        selectedAlbumIDs.count
    }

    var canDeleteSelection: Bool {
        selectedCount > 0
    }

    var canMergeSelection: Bool {
        selectedCount >= 2
    }

    var isAllVisibleSelected: Bool {
        !displayedAlbums.isEmpty && displayedAlbums.allSatisfy { selectedAlbumIDs.contains($0.id) }
    }

    func refresh() {
        refreshTask?.cancel()
        isLoading = true
        refreshTask = Task(priority: .userInitiated) { [weak self] in
            guard let self else { return }
            do {
                let groups = try await groupUseCase.listGroup()
                try Task.checkCancellation()
                allAlbums = groups
                let ids = Set(groups.map(\.id))
                pinnedAlbumIDs = pinnedAlbumIDs.intersection(ids)
                selectedAlbumIDs = selectedAlbumIDs.intersection(ids)
                isLoading = false
            } catch is CancellationError {
                isLoading = false
            } catch {
                isLoading = false
                print(error)
                Toast.error(error.localizedDescription)
            }
        }
    }

    func openAlbum(_ album: GroupEntity) {
        guard !isEditing else {
            toggleSelection(for: album)
            return
        }
        navigationDelegate?.viewModel(self, didSelect: EntityRef(id: album.id, name: album.name))
    }

    func setSearchText(_ text: String) {
        guard !isEditing else { return }
        searchText = text
    }

    func setSortOption(_ option: AlbumListSortOption) {
        sortOption = option
    }

    func beginEditing() {
        guard hasAlbums else { return }
        isEditing = true
        editorState = nil
        deleteConfirmation = nil
        mergeState = nil
    }

    func cancelEditing() {
        isEditing = false
        selectedAlbumIDs.removeAll()
        deleteConfirmation = nil
        mergeState = nil
    }

    func toggleSelection(for album: GroupEntity) {
        if selectedAlbumIDs.contains(album.id) {
            selectedAlbumIDs.remove(album.id)
        } else {
            selectedAlbumIDs.insert(album.id)
        }
    }

    func toggleSelectAll() {
        let visibleIDs = Set(displayedAlbums.map(\.id))
        guard !visibleIDs.isEmpty else { return }

        if visibleIDs.isSubset(of: selectedAlbumIDs) {
            selectedAlbumIDs.subtract(visibleIDs)
        } else {
            selectedAlbumIDs.formUnion(visibleIDs)
        }
    }

    func togglePin(for album: GroupEntity) {
        guard !isEditing else { return }
        if pinnedAlbumIDs.contains(album.id) {
            pinnedAlbumIDs.remove(album.id)
        } else {
            pinnedAlbumIDs.insert(album.id)
        }
    }

    func requestCreate() {
        guard !isEditing else { return }
        editorState = AlbumEditorState(mode: .create, name: "", description: "")
    }

    func requestEdit(_ album: GroupEntity) {
        guard !isEditing else { return }
        editorState = AlbumEditorState(mode: .edit(album), name: album.name, description: album.description)
    }

    func updateEditor(name: String? = nil, description: String? = nil) {
        guard var state = editorState else { return }
        if let name {
            state.name = name
        }
        if let description {
            state.description = description
        }
        state.validationMessage = validateEditor(name: state.name, description: state.description, excluding: currentEditingAlbumID).message
        editorState = state
    }

    func submitEditor() {
        guard var state = editorState else { return }
        let validation = validateEditor(name: state.name, description: state.description, excluding: currentEditingAlbumID)
        guard case .valid(let normalizedName, let normalizedDescription) = validation else {
            state.validationMessage = validation.message
            editorState = state
            return
        }

        state.name = normalizedName
        state.description = normalizedDescription ?? ""
        state.validationMessage = nil
        state.isSubmitting = true
        editorState = state

        Task {
            do {
                switch state.mode {
                case .create:
                    try await groupUseCase.createGroup(title: normalizedName, description: normalizedDescription ?? "")
                case .edit(let album):
                    try await groupUseCase.updateGroup(groupId: album.id, title: normalizedName, description: normalizedDescription)
                }
                editorState = nil
                refresh()
            } catch {
                var latestState = editorState ?? state
                latestState.isSubmitting = false
                latestState.validationMessage = error.localizedDescription
                editorState = latestState
            }
        }
    }

    func dismissEditor() {
        editorState = nil
    }

    func requestDelete(_ album: GroupEntity) {
        guard !isEditing else { return }
        deleteConfirmation = AlbumDeleteConfirmationState(
            groupIDs: [album.id],
            title: "删除“\(album.name)”?",
            message: "只会删除相册及成员关系，不会删除媒体本身。"
        )
    }

    func requestDeleteSelection() {
        guard canDeleteSelection else { return }
        deleteConfirmation = AlbumDeleteConfirmationState(
            groupIDs: Array(selectedAlbumIDs),
            title: "删除选中的 \(selectedCount) 个相册?",
            message: "只会删除相册及成员关系，不会删除媒体本身。"
        )
    }

    func confirmDelete() {
        guard let state = deleteConfirmation else { return }
        let ids = state.groupIDs
        deleteConfirmation = nil

        Task {
            do {
                try await groupUseCase.deleteGroups(groupIds: ids)
                selectedAlbumIDs.subtract(ids)
                pinnedAlbumIDs.subtract(ids)
                if isEditing && selectedAlbumIDs.isEmpty {
                    cancelEditing()
                }
                refresh()
            } catch {
                Toast.error(error.localizedDescription)
            }
        }
    }

    func dismissDeleteConfirmation() {
        deleteConfirmation = nil
    }

    func requestMergeSelection() {
        let albums = allAlbums.filter { selectedAlbumIDs.contains($0.id) }
        guard albums.count >= 2 else { return }
        mergeState = AlbumMergeState(
            mode: .mergeSelection,
            sourceIDs: albums.map(\.id),
            candidateIDs: albums.map(\.id),
            title: "合并相册",
            message: "选择一个保留相册，其他相册会被删除，但成员关系会自动转移。"
        )
    }

    func requestMergeInto(_ album: GroupEntity) {
        guard !isEditing else { return }
        let candidateIDs = allAlbums.filter { $0.id != album.id }.map(\.id)
        guard !candidateIDs.isEmpty else { return }
        mergeState = AlbumMergeState(
            mode: .mergeSingle(source: album),
            sourceIDs: [album.id],
            candidateIDs: candidateIDs,
            title: "合并“\(album.name)”",
            message: "选择一个保留相册，当前相册会被删除，但成员关系会自动转移。"
        )
    }

    func confirmMerge(targetID: Int64) {
        guard let state = mergeState else { return }
        let sourceIDs = state.sourceIDs.filter { $0 != targetID }
        guard !sourceIDs.isEmpty else { return }
        mergeState = nil

        Task {
            do {
                try await groupUseCase.mergeGroups(sourceIds: sourceIDs, targetId: targetID)
                selectedAlbumIDs.subtract(sourceIDs)
                pinnedAlbumIDs.subtract(sourceIDs)
                if case .mergeSelection = state.mode {
                    cancelEditing()
                }
                refresh()
            } catch {
                Toast.error(error.localizedDescription)
            }
        }
    }

    func dismissMerge() {
        mergeState = nil
    }

    func candidateAlbums(for state: AlbumMergeState) -> [GroupEntity] {
        let ids = Set(state.candidateIDs)
        let albums = allAlbums.filter { ids.contains($0.id) }
        let pinned = albums.filter { pinnedAlbumIDs.contains($0.id) }
        let regular = albums.filter { !pinnedAlbumIDs.contains($0.id) }
        return sortedAlbums(from: pinned) + sortedAlbums(from: regular)
    }

    func isPinned(_ album: GroupEntity) -> Bool {
        pinnedAlbumIDs.contains(album.id)
    }

    func isSelected(_ album: GroupEntity) -> Bool {
        selectedAlbumIDs.contains(album.id)
    }

    private var currentEditingAlbumID: Int64? {
        guard let editorState else { return nil }
        switch editorState.mode {
        case .create:
            return nil
        case .edit(let album):
            return album.id
        }
    }

    private func validateEditor(name: String, description: String, excluding albumID: Int64?) -> AlbumNameValidationResult {
        let normalizedName = name.trimmingCharacters(in: .whitespacesAndNewlines)
        let normalizedDescription = description.trimmingCharacters(in: .whitespacesAndNewlines)

        guard !normalizedName.isEmpty else {
            return .invalid(message: "相册名不能为空")
        }
        guard normalizedName.count <= 40 else {
            return .invalid(message: "相册名最多 40 个字符")
        }
        guard normalizedDescription.count <= 140 else {
            return .invalid(message: "描述最多 140 个字符")
        }

        let duplicated = allAlbums.contains {
            $0.id != albumID && $0.name.compare(normalizedName, options: [.caseInsensitive, .widthInsensitive]) == .orderedSame
        }
        if duplicated {
            return .invalid(message: "相册名已存在")
        }
        return .valid(normalizedName: normalizedName, normalizedDescription: normalizedDescription.isEmpty ? nil : normalizedDescription)
    }

    private func sort(_ albums: [GroupEntity]) -> [GroupEntity] {
        sortedAlbums(from: albums)
    }

    private func sortedAlbums(from albums: [GroupEntity]) -> [GroupEntity] {
        switch sortOption {
        case .count:
            return albums.sorted {
                if $0.mediaCount != $1.mediaCount { return $0.mediaCount > $1.mediaCount }
                return $0.name.localizedStandardCompare($1.name) == .orderedAscending
            }
        case .name:
            return albums.sorted {
                let result = $0.name.localizedStandardCompare($1.name)
                if result != .orderedSame { return result == .orderedAscending }
                return $0.mediaCount > $1.mediaCount
            }
        case .latest:
            return albums.sorted {
                if $0.updatedAt != $1.updatedAt { return $0.updatedAt > $1.updatedAt }
                return $0.name.localizedStandardCompare($1.name) == .orderedAscending
            }
        }
    }
}
