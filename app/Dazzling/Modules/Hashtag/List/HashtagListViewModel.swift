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
import SwiftUI

protocol HashTagListViewModelNavigationDelegate: AnyObject {
    func hashtagListViewModel(_ viewModel: HashtagListViewModel, navigateToMediaWith hashtag: HashtagEntity)
    func hashtagListViewModel(_ viewModel: HashtagListViewModel, requestCreateWith existingNames: Set<String>)
    func hashtagListViewModel(_ viewModel: HashtagListViewModel, requestEdit tag: HashtagEntity, existingNames: Set<String>)
    func hashtagListViewModel(_ viewModel: HashtagListViewModel, requestMerge sources: [HashtagEntity], allTags: [HashtagEntity])
    func hashtagListViewModel(_ viewModel: HashtagListViewModel, requestMergeInto selected: [HashtagEntity], allTags: [HashtagEntity])
}

enum HashTagListSortOption: String, CaseIterable {
    case name
    case count
    case createdAt

    var title: String {
        switch self {
        case .count:
            "数目"
        case .name:
            "名称"
        case .createdAt:
            "日期"
        }
    }
}

final class HashtagListViewModel: ObservableObject {
    private let tagUseCase: TagUseCase
    private var refreshTask: Task<Void, Never>?
    private var needsRefresh: Bool = false
    private let preferenceManager = HashtagPreferenceManager.shared
    weak var navigationDelegate: HashTagListViewModelNavigationDelegate?

    @Published private(set) var allTags: [HashtagEntity] = []
    @Published var searchText = ""
    @Published var sortOption: HashTagListSortOption = .count
    @Published var isEditing = false
    @Published private(set) var isLoading = true
    @Published private(set) var pinnedTagIDs: Set<Int64> = []
    @Published private(set) var selectedTagIDs: Set<Int64> = []
    @Published var isShowingDeleteAlert = false
    @Published var deletingEntity: HashtagEntity? = nil
    @Published private(set) var displayedTags: [HashtagEntity] = []
    var deleteAlertTitle: String {
        return (isEditing && deletingEntity == nil) ? "删除多个标签" : "删除标签"
    }

    var deleteAlertMessage: String {
        if let name = deletingEntity?.name {
            return "确定要删除 #\(name) 吗？"
        } else {
            return "确定要删除选中的 \(selectedTagIDs.count) 个标签吗？"
        }
    }

    init(tagUseCase: TagUseCase) {
        self.tagUseCase = tagUseCase
        self.pinnedTagIDs = preferenceManager.getPinnedIDs()
        bindDisplayedTags()
    }

    deinit {
        refreshTask?.cancel()
    }

   
    
    private var cancellables = Set<AnyCancellable>()

    private func bindDisplayedTags() {
        Publishers.CombineLatest4(
            $allTags,
            $searchText,
            $sortOption,
            $pinnedTagIDs
        )
        .map { [weak self] allTags, searchText, sortOption, pinnedTagIDs in
            guard let self else { return [] }

            let filtered = allTags.filter { tag in
                searchText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
                || tag.name.localizedCaseInsensitiveContains(searchText)
            }

            return filtered.sorted { lhs, rhs in
                let lPinned = pinnedTagIDs.contains(lhs.id)
                let rPinned = pinnedTagIDs.contains(rhs.id)

                if lPinned != rPinned {
                    return lPinned
                }

                return self.compare(lhs, rhs, by: sortOption)
            }
        }
        .receive(on: DispatchQueue.main)
        .assign(to: &$displayedTags)
    }

    var hasTags: Bool {
        !allTags.isEmpty
    }

    var selectedCount: Int {
        selectedTagIDs.count
    }

    var visibleSelectionCount: Int {
        displayedTags.filter { selectedTagIDs.contains($0.id) }.count
    }

    var canSelectAll: Bool {
        !displayedTags.isEmpty
    }

    var isAllVisibleSelected: Bool {
        canSelectAll && displayedTags.allSatisfy { selectedTagIDs.contains($0.id) }
    }

    var canMergeSelection: Bool {
        selectedCount >= 2
    }

    var canDeleteSelection: Bool {
        selectedCount > 0
    }

    func markAsDirty() {
        needsRefresh = true
        isEditing = false
        selectedTagIDs.removeAll()
    }

    func refreshIfNeeded() {
        guard needsRefresh, !isLoading else { return }
        refresh()
    }

    func refresh() {
        refreshTask?.cancel()
        isLoading = true
        refreshTask = Task(priority: .userInitiated) { @MainActor [weak self] in
            guard let self else { return }
            defer { isLoading = false }
            do {
                let tags = try await tagUseCase.listTag()
                try Task.checkCancellation()
                allTags = tags
                let validIDs = Set(tags.map(\.id))
                self.pinnedTagIDs.formIntersection(validIDs)
                self.selectedTagIDs.formIntersection(validIDs)
            } catch is CancellationError {
                //
            } catch {
                print(error)
                Toast.error(error.localizedDescription)
            }
        }
    }

    func setSearchText(_ text: String) {
        guard !isEditing else { return }
        searchText = text
    }

    func setSortOption(_ option: HashTagListSortOption) {
        sortOption = option
    }

    func beginEditing() {
        guard hasTags else { return }
        isEditing = true
    }

    func cancelEditing() {
        isEditing = false
        selectedTagIDs.removeAll()
    }

    func toggleSelection(for tag: HashtagEntity) {
        withAnimation(.spring(response: 0.3, dampingFraction: 0.7)) {
            if selectedTagIDs.contains(tag.id) {
                selectedTagIDs.remove(tag.id)
            } else {
                selectedTagIDs.insert(tag.id)
            }
        }
    }

    func toggleSelectAll() {
        let visibleIDs = Set(displayedTags.map(\.id))
        guard !visibleIDs.isEmpty else { return }

        withAnimation(.spring(response: 0.3, dampingFraction: 0.7)) {
            if visibleIDs.isSubset(of: selectedTagIDs) {
                selectedTagIDs.subtract(visibleIDs)
            } else {
                selectedTagIDs.formUnion(visibleIDs)
            }
        }
    }

    func togglePin(for tag: HashtagEntity) {
        guard !isEditing else { return }
        if pinnedTagIDs.contains(tag.id) {
            pinnedTagIDs.remove(tag.id)
        } else {
            pinnedTagIDs.insert(tag.id)
        }
        preferenceManager.savePinnedIDs(pinnedTagIDs)
    }

    func isPinned(_ tag: HashtagEntity) -> Bool {
        pinnedTagIDs.contains(tag.id)
    }

    func isSelected(_ tag: HashtagEntity) -> Bool {
        selectedTagIDs.contains(tag.id)
    }

    private func sortedTags(from tags: [HashtagEntity]) -> [HashtagEntity] {
        switch sortOption {
        case .name:
            return tags.sorted(by: .name(ascending: true))
        case .count:
            return tags.sorted(by: .count(ascending: false))
        case .createdAt:
            return tags.sorted(by: .count(ascending: false))
        }
    }

    func didSelectTag(_ tag: HashtagEntity) {
        if isEditing {
            return toggleSelection(for: tag)
        }
        navigationDelegate?.hashtagListViewModel(self, navigateToMediaWith: tag)
    }

    func didTapCreate() {
        let existingNames = Set(allTags.map { $0.name })
        navigationDelegate?.hashtagListViewModel(self, requestCreateWith: existingNames)
    }

    func didRequestEdit(_ tag: HashtagEntity) {
        let existingNames = Set(allTags.map { $0.name })
        navigationDelegate?.hashtagListViewModel(self, requestEdit: tag, existingNames: existingNames)
    }

    func mergeInto(_ tag: HashtagEntity) {
        navigationDelegate?.hashtagListViewModel(self, requestMergeInto: [tag], allTags: allTags)
    }

    func merge() {
        let sources = allTags.filter { tag in selectedTagIDs.contains(tag.id) }
        navigationDelegate?.hashtagListViewModel(self, requestMerge: sources, allTags: allTags)
    }

    func delete() {
        deletingEntity = nil
        isShowingDeleteAlert = true
    }

    func delete(for tag: HashtagEntity) {
        deletingEntity = tag
        isShowingDeleteAlert = true
    }

    func confirmDelete() {}

    private func compare(_ lhs: HashtagEntity, _ rhs: HashtagEntity, by option: HashTagListSortOption) -> Bool {
        switch option {
        case .name:
            return lhs.name.localizedStandardCompare(rhs.name) == .orderedAscending
        case .count:
            return lhs.mediaCount > rhs.mediaCount 
        case .createdAt:
            return lhs.createdAt > rhs.createdAt
        }
    }
}

