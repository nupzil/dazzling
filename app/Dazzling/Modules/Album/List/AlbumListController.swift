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

final class AlbumListController: BaseSwiftUIContainerViewController<AlbumListView> {
    let viewModel: AlbumListViewModel

    private var cancellables = Set<AnyCancellable>()
    private lazy var searchController = UISearchController(searchResultsController: nil)
    private lazy var sortMenuButton = makeSortMenuButton()

    init(viewModel: AlbumListViewModel) {
        self.viewModel = viewModel

        let rootView = AlbumListView(viewModel: viewModel)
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

    private func configureNavigationBar() {
        navigationItem.title = "相册"
        navigationItem.largeTitleDisplayMode = .never
    }

    private func configureSearchController() {
        searchController.obscuresBackgroundDuringPresentation = false
        searchController.searchBar.placeholder = "搜索相册"
        searchController.searchResultsUpdater = self
        searchController.automaticallyShowsCancelButton = false
        definesPresentationContext = true

        let textField = searchController.searchBar.searchTextField
        let container = UIView(frame: CGRect(x: 0, y: 0, width: 32, height: 32))
        sortMenuButton.frame = CGRect(x: 0, y: 0, width: 32, height: 32)
        container.addSubview(sortMenuButton)
        textField.rightView = container
        textField.rightViewMode = .always

        navigationItem.searchController = searchController
        navigationItem.hidesSearchBarWhenScrolling = false
    }

    private func configureBindings() {
        Publishers.CombineLatest4(
            viewModel.$isEditing,
            viewModel.$selectedAlbumIDs,
            viewModel.$sortOption,
            viewModel.$allAlbums
        )
        .receive(on: DispatchQueue.main)
        .sink { [weak self] _ in
            self?.updateNavigationItems()
            self?.updateToolbar()
            self?.syncSearchUI()
        }
        .store(in: &cancellables)

        viewModel.$searchText
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                self?.syncSearchUI()
            }
            .store(in: &cancellables)
    }

    private func syncSearchUI() {
        if viewModel.isEditing {
            searchController.isActive = false
            navigationItem.searchController = nil
        } else {
            navigationItem.searchController = searchController
            navigationItem.hidesSearchBarWhenScrolling = false
            if searchController.searchBar.text != viewModel.searchText {
                searchController.searchBar.text = viewModel.searchText
            }
        }
        sortMenuButton.menu = makeSortMenu()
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

            let editItem = UIBarButtonItem(
                title: "编辑",
                primaryAction: UIAction { [weak self] _ in
                    self?.viewModel.beginEditing()
                }
            )
            editItem.isEnabled = viewModel.hasAlbums

            navigationItem.rightBarButtonItems = [
                UIBarButtonItem(
                    systemItem: .add,
                    primaryAction: UIAction { [weak self] _ in
                        self?.viewModel.requestCreate()
                    }
                ),
                editItem
            ]
        }
    }

    private func updateToolbar() {
        guard let navigationController else { return }

        if viewModel.isEditing {
            let deleteItem = UIBarButtonItem(
                title: "删除",
                primaryAction: UIAction { [weak self] _ in
                    self?.viewModel.requestDeleteSelection()
                }
            )
            deleteItem.tintColor = .systemRed
            deleteItem.isEnabled = viewModel.canDeleteSelection

            let mergeItem = UIBarButtonItem(
                title: "合并",
                primaryAction: UIAction { [weak self] _ in
                    self?.viewModel.requestMergeSelection()
                }
            )
            mergeItem.isEnabled = viewModel.canMergeSelection

            toolbarItems = [
                deleteItem,
                .flexibleSpace(),
                UIBarButtonItem(
                    title: "\(viewModel.selectedCount) 已选",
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

    private func makeSortMenuButton() -> UIButton {
        let button = UIButton(type: .system)
        button.tintColor = .secondaryLabel
        button.setImage(UIImage(systemName: "arrow.up.arrow.down.circle"), for: .normal)
        button.showsMenuAsPrimaryAction = true
        button.menu = makeSortMenu()
        return button
    }

    private func makeSortMenu() -> UIMenu {
        UIMenu(
            title: "排序",
            children: AlbumListSortOption.allCases.map { option in
                UIAction(
                    title: option.title,
                    state: viewModel.sortOption == option ? .on : .off
                ) { [weak self] _ in
                    self?.viewModel.setSortOption(option)
                }
            }
        )
    }
}

extension AlbumListController: UISearchResultsUpdating {
    func updateSearchResults(for searchController: UISearchController) {
        viewModel.setSearchText(searchController.searchBar.text ?? "")
    }
}
