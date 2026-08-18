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

import AVFoundation
import Combine
import Kingfisher
import SnapKit
import SwiftUI
import UIKit

final class MediaViewerController: UIViewController, FirstLayoutExecutable {
    var hasCompletedInitialLayout: Bool = false

    var pendingLayoutCallbacks: [LayoutCallback] = []

    private var isManualScrolling = false

    private let viewModel: MediaViewerViewModel

    private var previewBar: MediaPreviewBar!

    private(set) var overlayView: MediaOverlayView!

    private let playerManager = VideoPlayerManager.shared

    private var collectionManager: MediaCollectionManager!

    private var cancellables = Set<AnyCancellable>()

    private let transitionDuration: TimeInterval = 0.3

    private var springDamping: CGFloat = 0.75

    private var isNeedHiddenOverlay = false

    private var preferencesManager: AppPreferencesManager = .shared

    private var autoPlayWorkItem: DispatchWorkItem?

    private var isOverlayReady = false
    private var isPreviewBarReady = false
    private var transitionCompletion: (() -> Void)?

    init(viewModel: MediaViewerViewModel) {
        self.viewModel = viewModel
        super.init(nibName: nil, bundle: nil)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLoad() {
        super.viewDidLoad()

        view.backgroundColor = .black

        collectionManager = MediaCollectionManager(dataProvider: self, preferencesManager: .shared)
        collectionManager.delegate = self
        view.addSubview(collectionManager.collectionView)
        collectionManager.collectionView.snp.makeConstraints { make in
            make.edges.equalToSuperview()
        }

        previewBar = MediaPreviewBar(dataProvider: self)
        previewBar.delegate = self

        overlayView = MediaOverlayView(previewBar: previewBar)
        overlayView.delegate = self
        view.addSubview(overlayView)
        overlayView.snp.makeConstraints { make in
            make.edges.equalToSuperview()
        }

        setupBindings()

        // 初始滚动位置
        onFirstLayout {
            guard let mediaId = self.viewModel.dataSource.current()?.id else { return }
            self.collectionManager.scrollToInitialOffset(for: mediaId)
            self.isOverlayReady = true
            self.checkEverythingReady()
        }
        previewBar.onFirstLayout {
            // 主动同步，不走 Delegate 回调逻辑
            guard let mediaId = self.viewModel.dataSource.current()?.id else { return }
            self.previewBar.scrollToInitialOffset(for: mediaId)
            self.previewBar.syncCurrentSelectedItem(at: .init(item: self.viewModel.dataSource.currentScrollingIndex, section: 0), animated: false)
            self.isPreviewBarReady = true
            self.checkEverythingReady()
        }
    }

    private func checkEverythingReady() {
        // 只有所有人都签到了，且转场在等待，才触发回调
        if isOverlayReady && isPreviewBarReady {
            transitionCompletion?()
            transitionCompletion = nil
        }
    }

    override func viewIsAppearing(_ animated: Bool) {
        super.viewIsAppearing(animated)
        collectionManager.updateLayout(size: view.bounds.size)
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()

        /// 同步 overlayView 的导航栏高度与 Toolbar 高度
        collectionManager.updateContentInsets(overlayView.contentInsets)

        /// 应该是具体实现方考虑频繁调用的问题, 而不是使用方
        if view.bounds.width > 0 {
            previewBar.updateReferenceViewportWidth(view.bounds.width)
        }

        /// 触发需要第一次渲染才能执行的方法
        triggerFirstLayoutIfNeeded(isValid: !view.bounds.isEmpty)
    }

    /// 此处如果使用了 iOS 18 的 zoom 转场能够发现 view.safeAreaInsets 有多次改变
    /// 其 bottom 值可能有两个变化 49 83，49 是 tabbar 的高度，但是该页面是隐藏了 tabbar 的，不知道是不是其 api 的 bug
    /// 但是其会影响我 overlayView 内部 make.bottom.equalTo(self.safeAreaLayoutGuide.snp.bottom) 的约束，并且没有还原回去
    /// 所以内部我暂时使用 UIWindow.safeArea 来填充一个 UIview 来作为安全边距
    /// 后续我可能不会考虑使用 iOS 18 的 zoom 转场 API 了
    // override func viewSafeAreaInsetsDidChange() {
    //    super.viewSafeAreaInsetsDidChange()
    // }

    override func viewWillAppear(_ animated: Bool) {
        super.viewWillAppear(animated)
        navigationController?.setNavigationBarHidden(true, animated: animated)
    }

    override func viewWillDisappear(_ animated: Bool) {
        super.viewWillDisappear(animated)
        navigationController?.setNavigationBarHidden(false, animated: animated)
    }

    func animateOverlaysIn() {
        UIView.animate(withDuration: 0.2, delay: 0, options: [.curveEaseOut], animations: {
            self.overlayView.alpha = 1.0
        }, completion: nil)
    }

    /// 发起 preview → bigCollectionView 转场
    func transitionFromPreview(from fromIndex: Int, to toIndex: Int) {
        guard let containerView = collectionManager.collectionView.superview else { return }

        let toIndexPath = IndexPath(item: toIndex, section: 0)

        guard let toPreviewCell = previewBar.cellForItem(at: toIndex),
              let fromCell = collectionManager.cellForItem(at: fromIndex)
        else {
            return
        }

        let fromImage = fromCell.imageView.imageView.image
        let toImage = toPreviewCell.imageView.image

        isManualScrolling = true

        let fromCanvas = UIImageView(image: fromImage)
        fromCanvas.contentMode = fromCell.imageView.contentMode
        fromCanvas.clipsToBounds = fromCell.imageView.clipsToBounds
        fromCanvas.frame = fromCell.imageView.convert(fromCell.imageView.bounds, to: containerView)
        containerView.insertSubview(fromCanvas, aboveSubview: collectionManager.collectionView)

        collectionManager.collectionView.alpha = 0
        collectionManager.collectionView.scrollToItem(at: toIndexPath, at: .centeredHorizontally, animated: false)
        collectionManager.collectionView.layoutIfNeeded()

        guard let targetCell = collectionManager.cellForItem(at: toIndex) else {
            cleanup(views: [fromCanvas])
            return
        }

        let toRect = targetCell.imageView.convert(targetCell.imageView.frame, to: containerView)

        let toCanvas = UIImageView(image: toImage)
        toCanvas.contentMode = fromCell.imageView.contentMode
        toCanvas.clipsToBounds = fromCell.imageView.clipsToBounds
        // 初始位置：覆盖在 fromCanvas 之上，但缩放变小
        toCanvas.frame = toRect
        toCanvas.alpha = 0
        toCanvas.transform = CGAffineTransform(scaleX: 0.5, y: 0.5)
        containerView.insertSubview(toCanvas, belowSubview: overlayView)

        fromCell.imageView.isHidden = true
        targetCell.imageView.isHidden = true
        collectionManager.collectionView.alpha = 1

        UIView.animate(
            withDuration: 0.35,
            delay: 0,
            usingSpringWithDamping: 0.85, // 稍微给一点点弹簧感，更生动
            initialSpringVelocity: 1.0,
            options: [.curveEaseOut],
            animations: {
                // 旧图淡出并轻微缩小
                fromCanvas.alpha = 0
                fromCanvas.transform = CGAffineTransform(scaleX: 0.92, y: 0.92)

                // 新图：回归正常大小并淡入
                toCanvas.alpha = 1
                toCanvas.transform = .identity
                // 如果 targetFrame 因为图片比例不同而有变化，这里会自动平滑过渡
                toCanvas.frame = toRect
            }
        ) { [weak self] _ in
            targetCell.imageView.isHidden = false
            fromCell.imageView.isHidden = false
            fromCanvas.removeFromSuperview()
            toCanvas.removeFromSuperview()
            self?.isManualScrolling = false
        }
    }

    private func cleanup(views: [UIView]) {
        views.forEach { $0.removeFromSuperview() }
        collectionManager.collectionView.alpha = 1
        isManualScrolling = false
    }

    private func setupBindings() {
        // 这个页面一般直接就有现成的数据了，立马获取其初始值, 否则初始滚动将无效
        previewBar.apply(viewModel.dataSource.allIDs)
        collectionManager.apply(viewModel.dataSource.allIDs)
        overlayView.configure(media: viewModel.currentItem!.item)
        playerManager.$isFinished
            .receive(on: DispatchQueue.main)
            .sink { [weak self] isFinished in
                if isFinished {
                    self?.playerManager.player.seek(to: .zero)
                }
            }
            .store(in: &cancellables)

        playerManager.$isPlaying
            .receive(on: DispatchQueue.main)
            .sink { [weak self] isPlaying in
                self?.overlayView.isPlaying = isPlaying
            }
            .store(in: &cancellables)

        playerManager.$bufferTime
            .receive(on: DispatchQueue.main)
            .sink { [weak self] bufferTime in
                self?.overlayView.playableTime = bufferTime
            }
            .store(in: &cancellables)

        playerManager.$currentTime
            .receive(on: DispatchQueue.main)
            .sink { [weak self] currentTime in
                self?.overlayView.playbackTime = currentTime
            }
            .store(in: &cancellables)

//        playerManager.$isLoading
//            .receive(on: DispatchQueue.main)
//            .sink { [weak self] isLoading in
//                self?.collectionManager.updateCellLoading(at: 0, loading: isLoading)
//            }
//            .store(in: &cancellables)

        viewModel.dataSource.$allIDs
            .receive(on: DispatchQueue.main)
            .sink { [weak self] items in
                self?.previewBar.apply(items)
                self?.collectionManager.apply(items)
            }
            .store(in: &cancellables)

        overlayView.title = "\((viewModel.currentItem?.currentIndex ?? 0) + 1)/\(viewModel.dataSource.total)"

        viewModel.$currentItem
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] item in
                guard let self, let item else { return }
                self.overlayView.title = "\(item.currentIndex + 1)/\(self.viewModel.dataSource.total)"
                self.overlayView.configure(media: item.item)
                /// 如果是 preview 触发的修改, 则不再同步回去
                if item.source != .previewBar {
                    self.previewBar.syncCurrentSelectedItem(
                        at: .init(item: item.currentIndex, section: 0)
                    )
                }
            }
            .store(in: &cancellables)
    }

    private func play(at index: Int, url: URL) {
        collectionManager.attachPlayer(playerManager.player, to: index)
        playerManager.play(url: url)
        DispatchQueue.main.asyncAfter(deadline: .now() + 2) {
            self.overlayView.setOverlay(hidden: true, animated: true)
        }
    }
}

extension MediaViewerController: MediaCollectionDataProvider {
    var totalCount: Int {
        viewModel.dataSource.total
    }

    func entity(at index: Int) -> MediaEntity? {
        viewModel.dataSource.item(at: index, preload: true)
    }

    func entity(for id: MediaID) -> MediaEntity? {
        viewModel.dataSource.item(for: id, preload: true)
    }
}

extension MediaViewerController: MediaCollectionDelegate {
    func mediaManagerDidTap(_ manager: MediaCollectionManager) {
        isNeedHiddenOverlay.toggle()
        overlayView.setOverlay(hidden: isNeedHiddenOverlay, animated: true)
    }

    func mediaManager(_ manager: MediaCollectionManager, didScrollOffsetX offsetX: CGFloat) {
        /// 如果下方触发的滚动, 则不再同步过去
        if !isManualScrolling {
            previewBar.syncToReferenceScroll(offsetX: offsetX)
        }
    }

    func mediaManager(_ manager: MediaCollectionManager, didScrollTo index: Int) {
        playerManager.stop()
        viewModel.updateCurrentMedia(at: index, source: .collectionView)
        guard preferencesManager.current.autoPlayVideo else { return }

        autoPlayWorkItem?.cancel()

        let delaySeconds = preferencesManager.current.autoPlayDelaySeconds

        let workItem = DispatchWorkItem { [weak self] in
            guard let self = self else { return }
            if self.viewModel.dataSource.currentScrollingIndex != index { return }
            guard collectionManager.isCellVisible(at: index) else { return }
            guard let entity = self.viewModel.entity(at: index), let url = entity.video?.url else {
                return
            }
            self.play(at: index, url: url)
        }

        autoPlayWorkItem = workItem

        DispatchQueue.main.asyncAfter(deadline: .now() + delaySeconds, execute: workItem)
    }
}

extension MediaViewerController: MediaPreviewBarDelegate {
    func previewBar(_ previewBar: MediaPreviewBar, didSelectItemAt indexPath: IndexPath) {
        let fromIndex = viewModel.dataSource.currentScrollingIndex
        if fromIndex != indexPath.item {
            playerManager.stop()
            viewModel.updateCurrentMedia(at: indexPath.item, source: .previewBar)
            transitionFromPreview(from: fromIndex, to: indexPath.item)
        }
    }
}

extension MediaViewerController: MediaOverlayDelegate {
    func mediaOverlay(_ view: MediaOverlayView, didTrigger action: OverlayAction) {
        switch action {
        case .back:
            viewModel.dismiss()
        case .tooglePip:
            return
        case .share:
            return
        case .saveToAlbum:
            return
        case .addToGroup:
            return
        case .addTag:
            return
        case .setPlaybackSpeed(let speed):
            playerManager.setSpeed(Float(speed))
        case .tapTag:
            return
        case .seek(to: let to):
            if playerManager.currentPlayingURL != nil {
                playerManager.seek(to: to)
                // 延时关闭 Overflay
                return
            }
            if let item = viewModel.currentItem, let url = item.item.video?.url {
                play(at: item.currentIndex, url: url)
                return
            }

        case .toggleFavorite:
            return
        case .delete:
            return
        case .togglePlayPause:
            if playerManager.isPlaying {
                playerManager.pause()
                return
            }
//            if playerManager.currentPlayingURL != nil {
//                if let item = viewModel.currentItem {
//                    // self.play(at: item.currentIndex, url: url)
//                    playerManager.play()
//                    collectionManager.attachPlayer(playerManager.player, to: item.currentIndex)
//                    return
//                }
//            }
            if let item = viewModel.currentItem, let url = item.item.video?.url {
                play(at: item.currentIndex, url: url)
                return
            }
            print("switch error togglePlayPause")
        case .step(seconds: let seconds):
            playerManager.step(by: seconds)
        // 延时关闭
        case .toggleOrientation:
            return
        }
    }
}

// MARK: - ZoomTransitionDelegate

extension MediaViewerController: MediaPreviewDetailParticipant {
    func previewDetailImageView() -> MediaClippingView? {
        guard let mediaId = viewModel.dataSource.current()?.id else {
            return nil
        }
        guard let cell = collectionManager.cellForItem(for: mediaId) else {
            return nil
        }
        return cell.imageView
    }

    func previewDetailImageViewFrame() -> CGRect? {
        guard let imageView = previewDetailImageView() else {
            return nil
        }
        return imageView.convert(imageView.frame, to: nil)
    }

    func previewDetailOverlayContainer() -> UIView? {
        overlayView
    }

    var previewDetailBackgroundColor: UIColor {
        view.backgroundColor ?? .black
    }

    func prepareForMediaPreviewTransition(completion: @escaping () -> Void) {
        if isOverlayReady && isPreviewBarReady {
            // 如果 viewDidLoad 里的那些初始化逻辑（包括滚动）已经早早跑完了
            completion()
        } else {
            // 如果还没跑完，就挂起这个 completion，等 checkEverythingReady 唤醒
            transitionCompletion = completion
        }
    }

    func previewDetailWillBeginPopTransition() {
        overlayView.setOverlay(hidden: true, animated: false)
    }

    var mediaOriginalSize: CGSize? {
        return viewModel.dataSource.current()?.size
    }
}

extension MediaViewerController: MediaPreviewInteractionProvider {
    
    
    func canBeginInteractivePopTransition() -> Bool {
        guard let mediaId = viewModel.dataSource.current()?.id else {
            return false
        }
        guard let cell = collectionManager.cellForItem(for: mediaId) else {
            return false
        }

        return cell.canBeginInteractivePopTransition()
    }
    
    func interactivePopReferenceHeight() -> CGFloat? {
        guard let mediaId = viewModel.dataSource.current()?.id else {
            return nil
        }
        guard let cell = collectionManager.cellForItem(for: mediaId) else {
            return nil
        }
        return cell.currentImageViewHeight
    }
    
    
}
