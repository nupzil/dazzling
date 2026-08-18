//
//  Created by Nupzil on 2026/3/5.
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
import Kingfisher
import SnapKit
import SwiftUI
import UIKit

final class LibraryController: UIViewController {
    private let viewModel: LibraryViewModel
    private var gridManager: LibraryGridManager!
    private let selectionToolbar = LibrarySelectionToolbarView()
    private var navigationManager: LibraryNavigationBarAdapter!
    private var cancellables = Set<AnyCancellable>()

    private var isInitialLayoutSettled = false
    private var onInitialLayoutSettled: (() -> Void)?

    init(viewModel: LibraryViewModel) {
        self.viewModel = viewModel
        super.init(nibName: nil, bundle: nil)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLoad() {
        super.viewDidLoad()

        navigationManager = LibraryNavigationBarAdapter(navigationItem: navigationItem, delegate: self)
        gridManager = LibraryGridManager(dataProvider: viewModel, delegate: self)

        view.addSubview(gridManager.collectionView)
        gridManager.collectionView.snp.makeConstraints { make in
            make.edges.equalToSuperview()
        }

        selectionToolbar.isHidden = true
        selectionToolbar.actionDelegate = self

        view.addSubview(selectionToolbar)
        selectionToolbar.snp.makeConstraints { make in
            make.leading.trailing.bottom.equalToSuperview()
        }
        setupBindings()

        // 与 UISearchController 配合
        definesPresentationContext = true
        viewModel.refresh()
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()

        if !isInitialLayoutSettled && view.bounds.width > 0 {
            /// 同步滚动进度
            isInitialLayoutSettled = true
            onInitialLayoutSettled?()
            onInitialLayoutSettled = nil
        }
    }
}

extension LibraryController: LibrarySelectionToolbarActionDelegate {
    func onShare() {}

    func onDelete() {}
}

extension LibraryController: LibraryGridManagerActionDelegate {
    func gridManager(_ manager: LibraryGridManager, didSelect id: MediaID, at indexPath: IndexPath) {
        viewModel.selectItem(id)
    }

    func gridManager(_ manager: LibraryGridManager, didRequestPreview id: MediaID, at indexPath: IndexPath) {
        viewModel.onDidSelectMedia(id)
    }

    func gridManagerDidZoomIn(_ manager: LibraryGridManager) {
        //
    }

    func gridManagerDidZoomOut(_ manager: LibraryGridManager) {
        //
    }
}

extension LibraryController: LibraryNavigationBarAdapterDelegate {
    func navAdapterDidTapSelect(_ adapter: LibraryNavigationBarAdapter) {
        viewModel.toggleSelection()
    }

    func navAdapter(_ adapter: LibraryNavigationBarAdapter, searchTextChanged text: String) {
        viewModel.updateSearchQuery(text)
    }
}

extension LibraryController {
    private func setupBindings() {
        bindLayout()
        bindSnapshot()

        viewModel.selectionManager.$isEditing
            .receive(on: RunLoop.main)
            .sink { [weak self] enable in
                guard let self = self else { return }
                // todo 增加切换动画
                if enable {
                    self.tabBarController?.tabBar.isHidden = true
                    self.selectionToolbar.isHidden = false
                } else {
                    self.tabBarController?.tabBar.isHidden = false
                    self.selectionToolbar.isHidden = true
                }
            }
            .store(in: &cancellables)

        viewModel.navState.objectWillChange
            .receive(on: RunLoop.main)
            .sink { [weak self] _ in
                guard let self = self else { return }
                self.navigationManager.update(state: self.viewModel.navState)
            }
            .store(in: &cancellables)

        viewModel.selectionManager.$selectedIDs
            .receive(on: RunLoop.main)
            .sink { [weak self] ids in
                self?.selectionToolbar.updateToolbar(selectedCount: ids.count)
            }
            .store(in: &cancellables)

        viewModel.selectionManager.$selectedIDs
            .dropFirst()
            .receive(on: DispatchQueue.main)
            .scan((old: Set<MediaID>(), new: Set<MediaID>())) { acc, new in
                (old: acc.new, new: new)
            }
            .sink { [weak self] pair in
                let changed = pair.old.symmetricDifference(pair.new)
                self?.gridManager.reconfigureItems(items: Array(changed))
            }
            .store(in: &cancellables)
    }

    private func bindSnapshot() {
        viewModel.$snapshot
            .receive(on: DispatchQueue.main)
            .sink { [weak self] snapshot in
                self?.gridManager.apply(snapshot)
            }
            .store(in: &cancellables)
    }

    private func bindLayout() {
        // 需要它来触发初次的 layout
        viewModel.$columnCount
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] columnCount in
                self?.gridManager.updateLayout(columnCount: columnCount)
            }
            .store(in: &cancellables)
    }
}

extension LibraryController: MediaPreviewListParticipant {
    func previewListActiveImageView() -> MediaClippingView? {
        guard let itemID = viewModel.dataProvider.dataSource.current()?.id else {
            return nil
        }
        guard let indexPath = gridManager.dataSourceAdapter.dataSource.indexPath(for: itemID) else {
            return nil
        }
        guard let cell = gridManager.collectionView.cellForItem(at: indexPath) as? LibraryGridCellView else {
            return nil
        }
        return cell.coverImageView
    }

    func previewListActiveImageViewFrame() -> CGRect? {
        guard let imageView = previewListActiveImageView() else {
            return nil
        }
        return imageView.convert(imageView.bounds, to: nil)
    }

    func prepareForMediaPreviewTransition(completion: @escaping () -> Void) {
        if isInitialLayoutSettled {
            completion()
        } else {
            onInitialLayoutSettled = completion
        }
    }
}

#Preview {
    RootCoordinatorView()
        .ignoresSafeArea()
}
