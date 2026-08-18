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
import UIKit

final class HashtagListController: BaseSwiftUIContainerViewController<HashtagListView> {
    let viewModel: HashtagListViewModel
    private var cancellables = Set<AnyCancellable>()
    private lazy var searchController = UISearchController(searchResultsController: nil)
    private lazy var moreButton: UIBarButtonItem = .init(image: UIImage(systemName: "ellipsis.circle"))
    private lazy var addButton: UIBarButtonItem = .init(
        title: "创建",
        primaryAction: UIAction { [weak self] _ in
            self?.viewModel.didTapCreate()
        }
    )

    init(viewModel: HashtagListViewModel) {
        self.viewModel = viewModel
        let rootView = HashtagListView(viewModel: viewModel)
        super.init(rootView: rootView)
    }

    @available(*, unavailable)
    @MainActor required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .systemGroupedBackground

        configureNavigationBar()
        configureSearchController()
        configureBindings()
        updateNavigationItems()
        updateToolbar()

        viewModel.refresh()
    }

    override func viewWillAppear(_ animated: Bool) {
        super.viewWillAppear(animated)
        viewModel.refreshIfNeeded()
    }

    private func configureNavigationBar() {
        navigationItem.title = "标签"
        navigationItem.largeTitleDisplayMode = .never
    }

    private func configureSearchController() {
        searchController.obscuresBackgroundDuringPresentation = false
        searchController.hidesNavigationBarDuringPresentation = false
        searchController.searchBar.placeholder = "搜索标签"
        searchController.searchResultsUpdater = self
        searchController.automaticallyShowsCancelButton = false

        navigationItem.searchController = searchController
        navigationItem.hidesSearchBarWhenScrolling = false

        definesPresentationContext = true
    }

    private func configureBindings() {
        Publishers.CombineLatest4(
            viewModel.$isEditing,
            viewModel.$selectedTagIDs,
            viewModel.$sortOption,
            viewModel.$allTags,
        )
        .receive(on: DispatchQueue.main)
        .sink { [weak self] _ in
            self?.updateNavigationItems()
            self?.updateToolbar()
            self?.updateSearchEnabledState()
        }
        .store(in: &cancellables)
    }

    private func updateSearchEnabledState() {
        let isEditing = viewModel.isEditing

        searchController.searchBar.isUserInteractionEnabled = !isEditing

        UIView.animate(withDuration: 0.25) {
            self.searchController.searchBar.alpha = isEditing ? 0.8 : 1.0

            if isEditing {
                self.searchController.searchBar.resignFirstResponder()
            }
        }
    }

    private func updateNavigationItems() {
        if viewModel.isEditing {
            navigationItem.hidesBackButton = true
            navigationItem.leftBarButtonItem = UIBarButtonItem(
                title: viewModel.isAllVisibleSelected ? "取消全选" : "全选",
                primaryAction: UIAction { [weak self] _ in
                    self?.viewModel.toggleSelectAll()
                }
            )
            navigationItem.rightBarButtonItems = [
                UIBarButtonItem(
                    title: "取消",
                    primaryAction: UIAction { [weak self] _ in
                        self?.viewModel.cancelEditing()
                    }
                )
            ]
        } else {
            navigationItem.hidesBackButton = false
            navigationItem.leftBarButtonItem = nil
            moreButton.menu = makeMoreMenu()
            navigationItem.rightBarButtonItems = [moreButton, addButton]
        }
    }

    private func updateToolbar() {
        guard let navigationController else { return }

        if viewModel.isEditing {
            let deleteItem = UIBarButtonItem(
                title: "删除",
                primaryAction: UIAction { [weak self] _ in
                    self?.viewModel.delete()
                }
            )
            deleteItem.tintColor = .systemRed
            deleteItem.isEnabled = viewModel.canDeleteSelection

            let mergeItem = UIBarButtonItem(
                title: "合并",
                primaryAction: UIAction { [weak self] _ in
                    self?.viewModel.merge()
                }
            )
            mergeItem.isEnabled = viewModel.canMergeSelection

            toolbarItems = [
                deleteItem,
                .flexibleSpace(),
                UIBarButtonItem(
                    title: "已选择 \(viewModel.selectedCount) 个项目",
                    style: .plain,
                    target: nil,
                    action: nil
                ),
                .flexibleSpace(),
                mergeItem
            ]
            navigationController.setToolbarHidden(false, animated: true)
        } else {
            toolbarItems = []
            navigationController.setToolbarHidden(true, animated: true)
        }
    }

    private func makeMoreMenu() -> UIMenu {
        UIMenu(title: "", children: [
            UIAction(
                title: "选择",
                image: UIImage(systemName: "checkmark.circle"),
                attributes: viewModel.allTags.isEmpty ? .disabled : []
            ) { [weak self] _ in
                self?.viewModel.beginEditing()
            },
            UIMenu(
                options: .displayInline,
                children: HashTagListSortOption.allCases.map { option in
                    UIAction(
                        title: option.title,
                        state: viewModel.sortOption == option ? .on : .off
                    ) { [weak self] _ in
                        self?.viewModel.setSortOption(option)
                    }
                }
            )
        ])
    }
}

extension HashtagListController: UISearchResultsUpdating {
    func updateSearchResults(for searchController: UISearchController) {
        viewModel.setSearchText(searchController.searchBar.text ?? "")
    }
}
