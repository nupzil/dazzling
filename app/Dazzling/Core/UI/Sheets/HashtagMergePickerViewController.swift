//
//  Created by Nupzil on 2026/4/9.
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
import SnapKit
import SwiftUI
import UIKit

final class HashtagMergePickerViewModel: ObservableObject {
    enum MergeMode {
        case merge(sources: [HashtagEntity])
        case mergeInto(selected: [HashtagEntity])
    }

    var onConfirm: (() -> Void)?

    @Published var keyword: String = ""
    @Published var showConfirmation: Bool = false
    @Published private(set) var isSubmitting: Bool = false
    @Published private(set) var targetEntity: HashtagEntity? = nil
    @Published private(set) var displayedTags: [HashtagEntity] = []

    var title: String {
        switch mode {
        case .mergeInto:
            return "合并至"
        case .merge:
            return "选择保留标签"
        }
    }

    var removedCount: Int {
        if case .merge = mode {
            // 如果目标已经在源列表里，移除的数量是总数减1
            return max(0, sources.count - 1)
        }
        return sources.count
    }

    let mode: MergeMode
    let sources: [HashtagEntity]
    private let allTags: [HashtagEntity]
    private let hashtagUseCase: TagUseCase

    var canSave: Bool {
        !isSubmitting && targetEntity != nil
    }

    init(mode: MergeMode, allTags: [HashtagEntity], hashtagUseCase: TagUseCase) {
        self.hashtagUseCase = hashtagUseCase

        var finalMode = mode
        var finalAllTags = allTags
        var finalSources: [HashtagEntity] = []

        switch mode {
        case .merge(sources: let sources):
            finalSources = sources
            finalAllTags = sources
        case .mergeInto(selected: let selected):
            finalSources = selected
            let remainingTags = allTags.filter { tag in
                !selected.contains(where: { $0.id == tag.id })
            }
            if remainingTags.isEmpty {
                finalMode = .merge(sources: selected)
                finalAllTags = allTags
            } else {
                finalAllTags = remainingTags
            }
        }

        self.mode = finalMode
        self.allTags = finalAllTags.sorted(by: .count(ascending: false))
        self.sources = finalSources.sorted(by: .count(ascending: false))

        if case .merge = finalMode {
            self.targetEntity = finalSources.first
        } else {
            self.targetEntity = nil
        }

        $keyword
            .debounce(for: .milliseconds(150), scheduler: DispatchQueue.main)
            .map { [weak self] keyword -> [HashtagEntity] in
                guard let self else { return [] }

                let filtered = keyword.isEmpty
                    ? self.allTags
                    : self.allTags.filter { $0.name.localizedCaseInsensitiveContains(keyword) }

                return filtered.sorted(by: .count(ascending: false))
            }
            .receive(on: DispatchQueue.main)
            .assign(to: &$displayedTags)
    }

    func onSelected(_ item: HashtagEntity) {
        targetEntity = item
    }

    func submit() async -> Bool {
        guard let targetId = targetEntity?.id, canSave else { return false }

        isSubmitting = true
        defer { isSubmitting = false }

        do {
            try await hashtagUseCase.mergeTags(sourceIds: sources.map { $0.id }, targetId: targetId)
            return true
        } catch {
            await UINotificationFeedbackGenerator().notificationOccurred(.error)
            Toast.error(error.localizedDescription)
            return false
        }
    }
}

final class HashtagMergePickerViewController: BaseSwiftUIContainerViewController<HashtagMergePickerView> {
    var onFinish: ((HashtagEntity?) -> Void)?
    private var saveTask: Task<Void, Never>?
    private let viewModel: HashtagMergePickerViewModel
    private var cancellables = Set<AnyCancellable>()

    private var doneButton: UIBarButtonItem!

    init(viewModel: HashtagMergePickerViewModel) {
        self.viewModel = viewModel
        let rootView = HashtagMergePickerView(viewModel: viewModel)
        super.init(rootView: rootView)
    }

    @available(*, unavailable)
    @MainActor required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        setupNavigationBar()
        setupBindings()
        navigationItem.title = viewModel.title
    }

    override func viewWillDisappear(_ animated: Bool) {
        super.viewWillDisappear(animated)
        saveTask?.cancel()
    }

    private func setupNavigationBar() {
        view.backgroundColor = .systemGroupedBackground

        navigationItem.leftBarButtonItem = UIBarButtonItem(systemItem: .cancel, primaryAction: UIAction { [weak self] _ in
            self?.onFinish?(nil)
            self?.dismiss(animated: true)
        })

        doneButton = UIBarButtonItem(systemItem: .done, primaryAction: UIAction { [weak self] _ in
            self?.viewModel.showConfirmation = true
        })

        navigationItem.rightBarButtonItem = doneButton
    }

    private func setupBindings() {
        viewModel.onConfirm = { [weak self] in
            self?.handleSave()
        }
        viewModel.$isSubmitting
            .receive(on: DispatchQueue.main)
            .sink { [weak self] loading in
                self?.setLoading(loading)
            }
            .store(in: &cancellables)
    }

    private func setLoading(_ loading: Bool) {
        if loading {
            setRightBarButtonLoading()
        } else {
            restoreRightBarButton(doneButton)
        }
        doneButton.isEnabled = !loading
        navigationItem.leftBarButtonItem?.isEnabled = !loading
    }

    private func handleSave() {
        guard viewModel.canSave, !viewModel.isSubmitting else { return }

        saveTask = Task {
            if await viewModel.submit() {
                if !Task.isCancelled {
                    self.dismiss(animated: true) { [weak self] in
                        guard let self, let targetEntity = viewModel.targetEntity else { return }
                        self.onFinish?(targetEntity)
                    }
                }
            }
        }
    }
}

struct HashtagMergePickerView: View {
    @FocusState private var isSearching: Bool
    @ObservedObject var viewModel: HashtagMergePickerViewModel

    var body: some View {
        ZStack {
            Color(.systemGroupedBackground).ignoresSafeArea()

            VStack(spacing: 0) {
                searchHeader

                List {
                    if case .mergeInto = viewModel.mode {
                        sourceTaskIndicator
                            .listRowInsets(EdgeInsets())
                            .listRowSeparator(.hidden)
                            .listRowBackground(Color.clear)
                    }

                    ForEach(viewModel.displayedTags) { tag in
                        tagCard(tag)
                            .listRowInsets(EdgeInsets())
                            .listRowSeparator(.hidden)
                            .listRowBackground(Color.clear)
                    }
                    if viewModel.displayedTags.isEmpty && !viewModel.keyword.isEmpty {
                        ContentUnavailableView.search(text: viewModel.keyword)
                            .padding(.top, 60)
                            .listRowInsets(EdgeInsets())
                            .listRowSeparator(.hidden)
                            .listRowBackground(Color.clear)
                    }
                }
                .listStyle(.plain)
                .scrollContentBackground(.hidden)
            }
            .ignoresSafeArea(.keyboard)
        }
        .confirmationDialog(
            "合并后，原有的 \(viewModel.removedCount) 个标签将被移除，所有媒体将归类到 #\(viewModel.targetEntity?.name ?? "") 下。",
            isPresented: $viewModel.showConfirmation,
            titleVisibility: .visible
        ) {
            Button("确认合并") { viewModel.onConfirm?() }
            Button("取消", role: .cancel) {}
        }
    }

    var searchHeader: some View {
        VStack(spacing: 0) {
            HStack(spacing: 12) {
                HStack(spacing: 8) {
                    Image(systemName: "magnifyingglass")
                        .foregroundColor(.secondary)
                        .font(.system(size: 15, weight: .bold))

                    TextField("搜索目标标签", text: $viewModel.keyword)
                        .font(.system(size: 16))
                        .focused($isSearching)

                    if !viewModel.keyword.isEmpty {
                        Button { viewModel.keyword = "" } label: {
                            Image(systemName: "xmark.circle.fill")
                                .foregroundColor(Color(.systemGray3))
                        }
                    }
                }
                .padding(.horizontal, 10)
                .padding(.vertical, 8)
                .background(isSearching ? Color(.tertiarySystemFill) : Color(.systemBackground))
                .cornerRadius(10)
                .overlay(
                    RoundedRectangle(cornerRadius: 10)
                        .stroke(isSearching ? Color.accentColor.opacity(0.3) : Color(.separator).opacity(0.2), lineWidth: 1)
                )
            }
            .padding(.horizontal, 16)
            .padding(.top, 12)
            .padding(.bottom, 12)
            .background(.ultraThinMaterial)

            Divider().opacity(0.5)
        }
        .animation(.snappy(duration: 0.25), value: isSearching)
    }

    var sourceTaskIndicator: some View {
        HStack(spacing: 6) {
            Text("合并 \(viewModel.sources.count) 个标签 →")
                .font(.system(size: 14))
                .foregroundColor(.secondary)

            if let target = viewModel.targetEntity {
                Text("#\(target.name)")
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundColor(.accentColor)
            } else {
                Text("选择目标标签")
                    .font(.system(size: 14))
                    .foregroundColor(.secondary.opacity(0.7))
            }
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 8)
        .opacity(viewModel.keyword.isEmpty ? 1 : 0.5)
        .animation(.spring(), value: viewModel.keyword.isEmpty)
    }

    func tagCard(_ tag: HashtagEntity) -> some View {
        let isSelected = viewModel.targetEntity?.id == tag.id

        return HStack(spacing: 16) {
            ZStack {
                Circle()
                    .fill(Color.accentColor.opacity(0.1))
                    .frame(width: 32, height: 32)
                Image(systemName: "tag.fill")
                    .font(.system(size: 12))
                    .foregroundColor(.accentColor)
            }

            VStack(alignment: .leading, spacing: 2) {
                Text(tag.name)
                    .font(.system(size: 16, weight: .semibold))
                    .foregroundColor(isSelected ? .accentColor : .primary)

                Text("\(tag.mediaCount) 个项目")
                    .font(.system(size: 12))
                    .foregroundColor(.secondary)
            }

            Spacer()

            Image(systemName: isSelected ? "checkmark.circle.fill" : "circle")
                .font(.system(size: 20))
                .foregroundColor(isSelected ? .accentColor : Color(.systemGray4))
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
        .padding(.horizontal, 16)
        .padding(.vertical, 5)
        .onTapGesture {
            UISelectionFeedbackGenerator().selectionChanged()
            withAnimation(.spring(response: 0.3, dampingFraction: 0.7)) {
                viewModel.onSelected(tag)
            }
        }
    }
}
