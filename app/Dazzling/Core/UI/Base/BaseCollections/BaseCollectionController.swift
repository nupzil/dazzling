//
//  Created by Nupzil on 2026/4/2.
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

import AVFoundation
import Combine
import SnapKit
import UIKit

/// 标记为 open 的表示是专门设计给子类覆盖用的, 一些 private(set) 是子类可以访问操作和配合 open 方法使用的
class BaseCollectionController: UIViewController, FirstLayoutExecutable {
    var hasCompletedInitialLayout: Bool = false
    var pendingLayoutCallbacks: [LayoutCallback] = []
    private var cancellables = Set<AnyCancellable>()

    private let dataProvider: MediaEntityProvider
    private let adapter: CollectionDataSourceAdapter
    private let preferencesManager: AppPreferencesManager = .shared
    private(set) var collectionView: UICollectionView!
    private(set) var viewModel: BaseCollectionViewModel
    private(set) var layoutFactory: CollectionLayoutFactory
    private lazy var pinchHandler = PinchScaleHandler()
    private let dateIndicator = DateIndicatorView()

    let playerManager = VideoPlayerManager.shared

    open var showsMediaKindFilters: Bool {
        return true
    }

    open var isScrollCursorEnabled: Bool {
        return true
    }

    private var toolbar = UIToolbar()
    private var titleLabel = UILabel()
    private var subtitleLabel = UILabel()
    private var selectButton: MediaBarButtonItem!
    private var navbarMoreMenu: MediaBarButtonItem!
    private var hideDateIndicatorTimer: Timer?
    private var lastTargetY: CGFloat = 0
    private var dateIndicatorWidth: CGFloat = 0
    private(set) lazy var showPhotosAction = UIAction(title: "显示图片", image: UIImage(systemName: "photo")) { [weak self] _ in
        self?.viewModel.updateKindsFilter(.image)
        self?.updateNavbarMoreMenuFilterActionState()
    }

    private(set) lazy var showVideosAction = UIAction(title: "显示视频", image: UIImage(systemName: "video")) { [weak self] _ in
        self?.viewModel.updateKindsFilter(.video)
        self?.updateNavbarMoreMenuFilterActionState()
    }

    private(set) lazy var toggleLayoutAction = UIAction(title: "切换到瀑布流", image: UIImage(systemName: "square.grid.3.x3.fill")) { [weak self] _ in
        //
    }

    private(set) lazy var zoomInAction: UIAction = .init(title: "放大", image: UIImage(systemName: "plus.magnifyingglass")) { [weak self] _ in
        self?.performZoom(isZoomingIn: true)
    }

    /// 缩小 Action
    private(set) lazy var zoomOutAction: UIAction = .init(title: "缩小", image: UIImage(systemName: "minus.magnifyingglass")) { [weak self] _ in
        self?.performZoom(isZoomingIn: false)
    }

    let selectionLabel: UILabel = {
        let label = UILabel()
        label.text = "Select Items"
        label.font = .systemFont(ofSize: 14, weight: .medium)
        label.textColor = .label
        label.textAlignment = .center
        return label
    }()

    init(dataProvider: MediaEntityProvider, viewModel: BaseCollectionViewModel, layoutFactory: CollectionLayoutFactory) {
        self.viewModel = viewModel
        self.dataProvider = dataProvider
        self.layoutFactory = layoutFactory
        self.adapter = CollectionDataSourceAdapter(dataProvider: dataProvider)
        super.init(nibName: nil, bundle: nil)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLoad() {
        super.viewDidLoad()

        setupNavigationBar()
        setupCollectionView()

        view.addSubview(toolbar)
        if isScrollCursorEnabled {
            view.addSubview(dateIndicator)
            dateIndicator.alpha = 0
        }

        toolbar.isHidden = true
        toolbar.isTranslucent = true
        toolbar.clipsToBounds = false
        toolbar.setItems(makeToolbarItems(), animated: false)
        toolbar.snp.makeConstraints { make in
            make.leading.trailing.equalToSuperview()
            make.bottom.equalTo(view.safeAreaLayoutGuide.snp.bottom)
        }
        setupBindings()
        setupGestureRecognizer()
        viewModel.refresh()
    }

    func updateLayout(to newFactory: CollectionLayoutFactory) {
        layoutFactory = newFactory
        let newLayout = configureLayout()
        collectionView.setCollectionViewLayout(newLayout, animated: true)
    }

    func cellForItem(for id: MediaID) -> UICollectionViewCell? {
        guard let indexPath = adapter.dataSource.indexPath(for: id) else {
            return nil
        }
        return collectionView.cellForItem(at: indexPath)
    }

    /// 可以被覆盖
    public func makeToolbarItems() -> [UIBarButtonItem] {
        let shareItem = MediaBarButtonItem(
            image: UIImage(systemName: "square.and.arrow.up"),
            role: .functional,
            action: { [weak self] _ in
                //
            }
        )

        let trashItem = MediaBarButtonItem(
            image: UIImage(systemName: "trash"),
            role: .functional,
            action: { [weak self] _ in
                //
            }
        )

        let moreItem = MediaBarButtonItem(
            image: UIImage(systemName: "ellipsis.circle"),
            role: .functional
        )
        moreItem.menu = provideToolbarMoreMenu()

        return [
            shareItem,
            .flexibleSpace(),
            UIBarButtonItem(customView: selectionLabel),
            .flexibleSpace(),
            trashItem,
            .fixedSpace(12),
            moreItem,
        ]
    }

    /// 可以被覆盖
    open func provideToolbarMoreMenu() -> UIMenu {
        UIMenu(children: [
            UIAction(title: "Copy", image: UIImage(systemName: "doc.on.doc")) { [weak self] _ in
                print("copy")
            },
            UIAction(title: "Add to Album", image: UIImage(systemName: "plus.rectangle.on.folder")) { [weak self] _ in
                print("add to album")
            },
        ])
    }

    /// 可以被覆盖
    open func provideNavigationBarMoreMenu() -> UIMenu {
        var actions: [UIMenuElement] = []
        if let scalableLayout = layoutFactory as? ScalableLayoutFactory {
            actions.append(zoomInAction)
            actions.append(zoomOutAction)
            zoomInAction.attributes = scalableLayout.canZoomIn ? [] : .disabled
            zoomOutAction.attributes = scalableLayout.canZoomOut ? [] : .disabled
        }

        if showsMediaKindFilters {
            let filterGroup = UIMenu(options: .displayInline, children: [showPhotosAction, showVideosAction])
            actions.append(filterGroup)
            let kinds = viewModel.currentState.filter.kinds
            if kinds.contains(.image) {
                showPhotosAction.image = UIImage(systemName: "checkmark")
            } else {
                showPhotosAction.image = nil
            }
            if kinds.contains(.video) {
                showVideosAction.image = UIImage(systemName: "checkmark")
            } else {
                showVideosAction.image = nil
            }

            // todo 等待接口支持
            // showPhotosAction.attributes = (state.photoCount > 0) ? [] : .disabled
            // showVideosAction.attributes = (state.videoCount > 0) ? [] : .disabled
        }

        return UIMenu(children: actions)
    }

    /// 时间游标的时间
    open func businessDate(for item: MediaEntity) -> Date {
        return item.createdAt
    }

    open func makeContextMenu(for entity: MediaEntity) -> UIMenu {
        let share = UIAction(title: "分享", image: UIImage(systemName: "square.and.arrow.up")) { _ in }
        let delete = UIAction(title: "删除", image: UIImage(systemName: "trash"), attributes: .destructive) { _ in }
        return UIMenu(title: "", children: [share, delete])
    }

    func performNavigation(for entity: MediaEntity) {}
}

extension BaseCollectionController {
    private func refreshToolbar(selectedCount: Int) {
        selectionLabel.text = selectedCount > 0 ? "Selected \(selectedCount)" : "Select Items"
        toolbar.items?.forEach { item in
            guard let mediaItem = item as? MediaBarButtonItem else {
                return
            }
            switch mediaItem.role {
            case .functional:
                mediaItem.isEnabled = selectedCount > 0
            case .global:
                mediaItem.isEnabled = true
            }
        }
    }

    private func refreshNavigationBar(isEditing: Bool) {
        selectButton.title = isEditing ? "取消" : "选择"
        navbarMoreMenu.isHidden = isEditing
        navigationItem.setHidesBackButton(isEditing, animated: true)
    }

    private func configureLayout() -> UICollectionViewLayout {
        let layout = layoutFactory.makeLayout()
        return layout
    }

    private func setupCollectionView() {
        collectionView = UICollectionView(frame: .zero, collectionViewLayout: configureLayout())
        adapter.setup(collectionView: collectionView, cellType: .GridCell)
        view.addSubview(collectionView)

        collectionView.bounces = true
        collectionView.delegate = self
        collectionView.allowsSelection = true
        collectionView.allowsMultipleSelection = false
        collectionView.backgroundColor = .clear
        collectionView.decelerationRate = .fast
        collectionView.alwaysBounceHorizontal = false
        collectionView.showsHorizontalScrollIndicator = false
        collectionView.contentInsetAdjustmentBehavior = .automatic
        collectionView.snp.makeConstraints {
            $0.edges.equalToSuperview()
        }
    }

    private func setupNavigationBar() {
        let stack = UIStackView(arrangedSubviews: [
            titleLabel,
            subtitleLabel,
        ])

        stack.spacing = 1.5
        stack.axis = .vertical
        stack.alignment = .center
        stack.distribution = .fill

        titleLabel.text = viewModel.currentState.title
        titleLabel.font = .systemFont(ofSize: 17, weight: .semibold)

        subtitleLabel.font = .systemFont(ofSize: 12, weight: .regular)
        subtitleLabel.textColor = .secondaryLabel
        subtitleLabel.text = viewModel.currentState.subtitle
        // 1张图片, 101 段视频

        let titleView = UIView()
        titleView.addSubview(stack)

        stack.snp.makeConstraints { make in
            make.centerX.centerY.equalTo(titleView)
        }

        navigationItem.titleView = titleView

        selectButton = MediaBarButtonItem(title: "选择", action: { [weak self] _ in
            self?.viewModel.send(.toggleEdit)
        })

        navbarMoreMenu = MediaBarButtonItem(image: UIImage(systemName: "ellipsis.circle"), role: .functional)
        navbarMoreMenu.menu = provideNavigationBarMoreMenu()

        navigationItem.rightBarButtonItems = [
            navbarMoreMenu,
            selectButton,
        ]
    }

    private func setupGestureRecognizer() {
        let pinchGesture = UIPinchGestureRecognizer(target: self, action: #selector(handlePinch(_:)))
        collectionView.addGestureRecognizer(pinchGesture)
        pinchHandler.onStepTriggered = { [weak self] isZoomingIn in
            self?.performZoom(isZoomingIn: isZoomingIn)
        }
    }

    @objc func handlePinch(_ gesture: UIPinchGestureRecognizer) {
        pinchHandler.handle(gesture)
    }

    private func performZoom(isZoomingIn: Bool) {
        guard var factory = layoutFactory as? ScalableLayoutFactory else { return }

        let newCount = factory.nextStep(isZoomingIn: isZoomingIn)
        guard newCount != factory.columnCount else { return }

        factory.columnCount = newCount
        let newLayout = factory.makeLayout()

        collectionView.setCollectionViewLayout(newLayout, animated: true)

        let generator = UIImpactFeedbackGenerator(style: .medium)
        generator.impactOccurred()

        updateNavbarMoreMenuActionState()
    }

    private func updateNavbarMoreMenuActionState() {
        guard let factory = layoutFactory as? ScalableLayoutFactory else { return }
        zoomInAction.attributes = factory.canZoomIn ? [] : .disabled
        zoomOutAction.attributes = factory.canZoomOut ? [] : .disabled
        navbarMoreMenu.menu = provideNavigationBarMoreMenu()
    }

    private func updateNavbarMoreMenuFilterActionState() {
        let kinds = viewModel.currentState.filter.kinds
        if kinds.contains(.image) {
            showPhotosAction.image = UIImage(systemName: "checkmark")
        } else {
            showPhotosAction.image = nil
        }
        if kinds.contains(.video) {
            showVideosAction.image = UIImage(systemName: "checkmark")
        } else {
            showVideosAction.image = nil
        }

        // todo 等待接口支持
        // showPhotosAction.attributes = (state.photoCount > 0) ? [] : .disabled
        // showVideosAction.attributes = (state.videoCount > 0) ? [] : .disabled

        navbarMoreMenu.menu = provideNavigationBarMoreMenu()
    }

    private func setupBindings() {
        viewModel.statePublisher
            .map(\.sections)
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] sections in
                self?.adapter.apply(sections, animating: true)
            }
            .store(in: &cancellables)

        viewModel.statePublisher
            .map(\.title)
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] title in
                self?.titleLabel.text = title
            }
            .store(in: &cancellables)

        viewModel.statePublisher
            .map(\.subtitle)
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] subtitle in
                self?.subtitleLabel.text = subtitle
            }
            .store(in: &cancellables)

        viewModel.statePublisher
            .map(\.selectedIDs)
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] ids in
                self?.refreshToolbar(selectedCount: ids.count)
            }
            .store(in: &cancellables)

        viewModel.statePublisher
            .map(\.selectedIDs)
            .dropFirst()
            .receive(on: DispatchQueue.main)
            .scan((old: Set<MediaID>(), new: Set<MediaID>())) { acc, new in
                (old: acc.new, new: new)
            }
            .sink { [weak self] pair in
                let changed = pair.old.symmetricDifference(pair.new)
                self?.adapter.reconfigure(items: Array(changed))
            }
            .store(in: &cancellables)

        viewModel.statePublisher
            .map(\.isEditing)
            .receive(on: RunLoop.main)
            .sink { [weak self] enable in
                guard let self = self else { return }
                self.refreshNavigationBar(isEditing: enable)

                // todo 增加切换动画
                self.toolbar.isHidden = !enable
                if !self.hidesBottomBarWhenPushed {
                    self.tabBarController?.tabBar.isHidden = enable
                }
            }
            .store(in: &cancellables)
    }

    private func showIndicator() {
        hideDateIndicatorTimer?.invalidate() // 重置计时器

        if dateIndicator.alpha < 1 {
            UIView.animate(withDuration: 0.2) {
                self.dateIndicator.alpha = 1
            }
        }

        // 停止滚动 1.5 秒后自动消失
        hideDateIndicatorTimer = Timer.scheduledTimer(withTimeInterval: 3.5, repeats: false) { [weak self] _ in
            UIView.animate(withDuration: 0.3) {
                self?.dateIndicator.alpha = 0
            }
        }
    }
}

extension BaseCollectionController: UICollectionViewDelegate {
    func scrollViewDidScroll(_ scrollView: UIScrollView) {
        guard isScrollCursorEnabled else { return }

        let contentHeight = scrollView.contentSize.height - scrollView.bounds.height
        guard contentHeight > 0 else { return }
        let visibleIndices = collectionView.indexPathsForVisibleItems.sorted()
        guard let lastPath = visibleIndices.last else { return }

        guard let mediaItem = adapter.itemIdentifier(for: lastPath) else { return }

//        let totalCount = viewModel.currentState.total

//        let progress = layoutFactory.calculateProgress(for: lastPath.item, totalCount: totalCount)
        let progress = scrollView.contentOffset.y / contentHeight

        let clampedProgress = max(0, min(1, progress))

        // 2. 计算可视区范围 (避开 Navbar 和 Toolbar)
        // 使用 safeAreaInsets 确保游标不会滑入状态栏或底部拉杆区
        let topPadding = view.safeAreaInsets.top + 20
        let bottomPadding = view.safeAreaInsets.bottom + 20
        let availableHeight = view.bounds.height - topPadding - bottomPadding

        let targetY = topPadding + (availableHeight * clampedProgress)

        guard abs(targetY - lastTargetY) > 0.5 else { return }

        dateIndicator.update(with: businessDate(for: mediaItem))

        if dateIndicatorWidth == 0 {
            let targetSize = dateIndicator.systemLayoutSizeFitting(UIView.layoutFittingCompressedSize)
            dateIndicatorWidth = targetSize.width
            dateIndicator.frame = CGRect(
                x: view.bounds.width - targetSize.width - 15,
                y: topPadding - targetSize.height / 2,
                width: targetSize.width,
                height: targetSize.height
            )
        }

        UIView.animate(
            withDuration: 0.2,
            delay: 0,
            usingSpringWithDamping: 0.9,
            initialSpringVelocity: 0,
            options: [.allowUserInteraction, .beginFromCurrentState, .curveEaseOut]
        ) {
            self.dateIndicator.center.y = targetY - 18
        }

        if targetY - topPadding > 100 {
            showIndicator()
        }
    }

    func collectionView(_ collectionView: UICollectionView, didSelectItemAt indexPath: IndexPath) {
        guard let mediaId = adapter.itemIdentifier(at: indexPath) else { return }
        viewModel.didTapItem(mediaId)
    }

    /// 长按 Cell 抬手时触发
    func collectionView(_ collectionView: UICollectionView, contextMenuConfiguration configuration: UIContextMenuConfiguration, highlightPreviewForItemAt indexPath: IndexPath) -> UITargetedPreview? {
        guard let cell = collectionView.cellForItem(at: indexPath) as? MediaPreviewContextMenuProviding else {
            return nil
        }

        let parameters = UIPreviewParameters()
        parameters.backgroundColor = .clear
        return UITargetedPreview(view: cell.previewSourceView, parameters: parameters)
    }

    /// ContextMenu 消失时触发
    func collectionView(_ collectionView: UICollectionView, contextMenuConfiguration configuration: UIContextMenuConfiguration, dismissalPreviewForItemAt indexPath: IndexPath) -> UITargetedPreview? {
        guard let cell = collectionView.cellForItem(at: indexPath) as? MediaPreviewContextMenuProviding else {
            return nil
        }
        let parameters = UIPreviewParameters()
        parameters.backgroundColor = .clear
        return UITargetedPreview(view: cell.previewSourceView, parameters: parameters)
    }

    func collectionView(_ collectionView: UICollectionView, contextMenuConfigurationForItemsAt indexPaths: [IndexPath], point: CGPoint) -> UIContextMenuConfiguration? {
        guard let indexPath = indexPaths.first else { return nil }
        guard let entity = adapter.itemIdentifier(for: indexPath) else { return nil }

        return UIContextMenuConfiguration(
            identifier: indexPath as NSCopying,
            previewProvider: {
                let vc = ContextMenuPreviewViewController(entity: entity)
                vc.playerDelegate = self
                vc.playbackProvider = self.playerManager
                return vc
            },
            actionProvider: { _ in
                self.makeContextMenu(for: entity)
            }
        )
    }

    func collectionView(_ collectionView: UICollectionView, willPerformPreviewActionForMenuWith configuration: UIContextMenuConfiguration, animator: any UIContextMenuInteractionCommitAnimating) {
        guard let indexPath = configuration.identifier as? IndexPath,
              let entity = adapter.itemIdentifier(for: indexPath)
        else {
            return
        }
        animator.addCompletion {
            self.viewModel.didTapItem(entity.id)
        }
    }
}

extension BaseCollectionController: ContextMenuPreviewViewPlayable {
    func play(entity: MediaEntity) -> AVPlayer? {
        guard entity.type.isVideo, let url = entity.video?.url else { return nil }
        playerManager.play(url: url)
        return playerManager.player
    }

    func stop(entity: MediaEntity) {
        if entity.type.isVideo {
            playerManager.stop()
        }
    }
}
