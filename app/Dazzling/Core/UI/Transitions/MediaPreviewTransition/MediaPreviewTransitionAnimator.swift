//
//  Created by Nupzil on 2026/3/26.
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

import UIKit

protocol MediaPreviewListParticipant: AnyObject {
    func previewListActiveImageView() -> MediaClippingView?

    /// 起始图在 Window 中的坐标
    func previewListActiveImageViewFrame() -> CGRect?

    func prepareForMediaPreviewTransition(completion: @escaping () -> Void)
    
    
//    /// 圆角，用于转场动画同步
//    func previewListCornerRadius() -> CGFloat
//        
//    /// 控制 SwiftUI List 中对应 Cell 的显隐状态（防止动画过程中原图重叠）
//    func updateSourceCellVisibility(isVisible: Bool)
}

protocol MediaPreviewDetailParticipant: AnyObject {
    func previewDetailImageView() -> MediaClippingView?
    func previewDetailImageViewFrame() -> CGRect?

    /// 整体 Overlay 镜像（包含 NavBar/Toolbar 等）
    func previewDetailOverlayContainer() -> UIView?

    /// 镜像容器的底色（物理遮盖用）
    var previewDetailBackgroundColor: UIColor { get }

    func prepareForMediaPreviewTransition(completion: @escaping () -> Void)

    func previewDetailWillBeginPopTransition()

    /// 媒体原始尺寸
    var mediaOriginalSize: CGSize? { get }
}

protocol MediaPreviewInteractionProvider: AnyObject {
    /// 询问当前是否满足触发交互式 Pop 的条件（如：ScrollView 已经在顶端）
    func canBeginInteractivePopTransition() -> Bool

    /// 提供一个参考高度用于计算滑动百分比（通常是图片在屏幕上的高度或 contentSize.height）
    func interactivePopReferenceHeight() -> CGFloat?
}

class MediaPreviewTransitionDelegate: NSObject, UINavigationControllerDelegate {
    private var isInteracting = false

    private var interactionController: UIPercentDrivenInteractiveTransition?
    private var interactionTransitionAnimator: MediaPreviewInteractionTransitionAnimator?
    private weak var navigationController: UINavigationController?
    private weak var interactionProvider: MediaPreviewInteractionProvider?

    func bind(to navigationController: UINavigationController, provider: MediaPreviewInteractionProvider) {
        if navigationController.delegate === self { return }

        navigationController.delegate = self

        interactionProvider = provider
        self.navigationController = navigationController

        // 绑定侧滑手势
        let pan = UIPanGestureRecognizer(target: self, action: #selector(handleEdgePan(_:)))
        pan.delegate = self
        navigationController.view.addGestureRecognizer(pan)

        // 关键：禁用系统自带的手势代理，避免冲突
        navigationController.interactivePopGestureRecognizer?.isEnabled = false
    }

    @objc private func handleEdgePan(_ gesture: UIScreenEdgePanGestureRecognizer) {
        guard let view = gesture.view, let nav = navigationController else { return }

        let translation = gesture.translation(in: view)

        let referenceHeight = interactionProvider?.interactivePopReferenceHeight() ?? (view.bounds.height / 2)

        let velocity = gesture.velocity(in: view)

        let progress = max(0, min(1, abs(translation.y) / referenceHeight))
        // 同样，速度也取绝对值用于判定爆发力
        let absVelocityY = abs(velocity.y)

        let isVerticalGesture = absVelocityY > abs(velocity.x)
        let meetsThreshold = progress > 0.25 || absVelocityY > 600

        switch gesture.state {
        case .began:
            isInteracting = true
            interactionController = UIPercentDrivenInteractiveTransition()
            nav.popViewController(animated: true)
        case .changed:
            interactionController?.update(progress)
            interactionTransitionAnimator?.updateViewPositionWithTranslation(translationY: translation.y)
        case .ended, .cancelled:
            isInteracting = false
            // 判定：滑动超过 35% 或者 滑动速度足够快，则视为完成
            if meetsThreshold && isVerticalGesture && gesture.state != .cancelled {
                interactionTransitionAnimator?.animateCompletion { [weak self] in
                    self?.navigationController?.delegate = nil
                    self?.navigationController = nil
                }
                interactionController?.finish()
                interactionController = nil
            } else {
                interactionTransitionAnimator?.animateResetPosition()
                interactionController?.cancel()
                interactionController = nil
            }

        default:
            isInteracting = false
            interactionTransitionAnimator?.animateResetPosition()
            interactionController?.cancel()
            interactionController = nil
        }
    }

    func navigationController(
        _ navigationController: UINavigationController,
        animationControllerFor operation: UINavigationController.Operation,
        from fromVC: UIViewController,
        to toVC: UIViewController
    ) -> UIViewControllerAnimatedTransitioning? {
        if operation == .none { return nil }
        let animator = MediaPreviewTransitionAnimator()
        animator.operation = operation

        if operation == .push {
            // Push: List -> Detail
            animator.listParticipant = fromVC as? MediaPreviewListParticipant
            animator.detailParticipant = toVC as? MediaPreviewDetailParticipant
        } else if operation == .pop {
            // Pop: Detail -> List
            animator.listParticipant = toVC as? MediaPreviewListParticipant
            animator.detailParticipant = fromVC as? MediaPreviewDetailParticipant
        }

        // 只有当两个参与者都成功识别时，才返回自定义动画器
        // 否则返回 nil 使用系统默认转场，避免黑屏
        guard animator.listParticipant != nil, animator.detailParticipant != nil else {
            return nil
        }

        if operation == .pop && isInteracting {
            let interactionTransitionAnimator = MediaPreviewInteractionTransitionAnimator()

            interactionTransitionAnimator.listParticipant = animator.listParticipant
            interactionTransitionAnimator.detailParticipant = animator.detailParticipant
            self.interactionTransitionAnimator = interactionTransitionAnimator
            return interactionTransitionAnimator
        }

        return animator
    }

    func navigationController(
        _ navigationController: UINavigationController,
        interactionControllerFor animationController: UIViewControllerAnimatedTransitioning
    ) -> UIViewControllerInteractiveTransitioning? {
        // 如果当前是手势触发的，则返回 interactionController
        return isInteracting ? interactionController : nil
    }
}

extension MediaPreviewTransitionDelegate: UIGestureRecognizerDelegate {
    func gestureRecognizerShouldBegin(_ gestureRecognizer: UIGestureRecognizer) -> Bool {
        guard let pan = gestureRecognizer as? UIPanGestureRecognizer else { return false }
        let velocity = pan.velocity(in: pan.view)

        let absVelocityY = abs(velocity.y)
        let absVelocityX = abs(velocity.x)

        // 2. 判定：
        // - 纵向速度必须明显大于横向速度（防止侧滑返回和上下滑动冲突）
        // - 纵向速度必须达到一个基础阈值（比如 100），防止极其轻微的抖动误触发
        guard absVelocityY > absVelocityX && absVelocityY > 100 else {
            return false
        }

        // 2. 状态过滤：询问详情页当前是否允许触发（如是否已滚到顶）
        return interactionProvider?.canBeginInteractivePopTransition() ?? false
    }

    func gestureRecognizer(_ gestureRecognizer: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith otherGestureRecognizer: UIGestureRecognizer) -> Bool {
        // 关键：允许转场手势与 Cell 内部的 ScrollView 手势共存
        // 这样当 ScrollView 无法滚动时，转场手势能无缝接管
        return true
    }
}

class MediaPreviewTransitionAnimator: NSObject {
    var operation: UINavigationController.Operation = .none

    /// 列表参与者：负责提供格子的起始/终点坐标
    weak var listParticipant: MediaPreviewListParticipant?

    /// 预览详情参与者：负责提供全屏大图和 Overlay 镜像
    weak var detailParticipant: MediaPreviewDetailParticipant?
}

extension MediaPreviewTransitionAnimator: UIViewControllerAnimatedTransitioning {
    func transitionDuration(using transitionContext: (any UIViewControllerContextTransitioning)?) -> TimeInterval {
        return 0.34
    }

    func animateTransition(using transitionContext: any UIViewControllerContextTransitioning) {
        guard operation != .none else { return transitionContext.completeTransition(true) }

        guard
            let listParticipant = listParticipant,
            let detailParticipant = detailParticipant,
            let toView = transitionContext.view(forKey: .to),
            let fromView = transitionContext.view(forKey: .from)
        else {
            return transitionContext.completeTransition(false)
        }

        let container = transitionContext.containerView

        if operation == .push {
            container.addSubview(toView)
        } else {
            container.insertSubview(toView, aboveSubview: fromView)
        }

        if operation == .push {
            toView.alpha = 0
            toView.setNeedsLayout()
            toView.layoutIfNeeded()
            detailParticipant.prepareForMediaPreviewTransition { [weak self] in
                self?.pushTransition(using: transitionContext)
            }
        } else {
            toView.alpha = 1
            toView.setNeedsLayout()
            toView.layoutIfNeeded()
            listParticipant.prepareForMediaPreviewTransition { [weak self] in
                self?.popTransition(using: transitionContext)
            }
        }
    }

    func popTransition(using transitionContext: any UIViewControllerContextTransitioning) {
        guard
            let fromView = transitionContext.view(forKey: .from),
            let toVC = transitionContext.viewController(forKey: .to),
            let toView = transitionContext.view(forKey: .to),
            let listParticipant = listParticipant,
            let detailParticipant = detailParticipant,
            let toImage = listParticipant.previewListActiveImageView(),
            let toImageFrame = listParticipant.previewListActiveImageViewFrame(),
            let fromImage = detailParticipant.previewDetailImageView(),
            let fromImageFrame = detailParticipant.previewDetailImageViewFrame()
        else {
            return transitionContext.completeTransition(false)
        }

        // 此时 toView 已经被添加到 transitionContext.containerView 了
        guard let container = toVC.tabBarController?.view ?? toView.window ?? transitionContext.containerView.window else {
            return transitionContext.completeTransition(false)
        }

        /// 无需还原的一些行为
        detailParticipant.previewDetailWillBeginPopTransition()

        /// toVC 不动就行, 它的 tabbar navbar 和 alpha 都应该是最终状态
        /// 需要覆盖掉系统默认的动画, 它会根据你的动画时间, 执行一个默认的动画
        /// 这个行为可能是 fromView 的 viewWillDisappear setNavigationBarHidden 触发的
        /// 这里不能猜测 fromView 是不是会调用, 以及是否传递了 animated = true 作为参数, 这里直接禁掉
        toVC.tabBarController?.tabBar.layer.removeAllAnimations()
        toVC.navigationController?.navigationBar.layer.removeAllAnimations()

        /// toView 不需要参与动画, 只需要作为背景
        toView.alpha = 1
        /// 目标 ImageView 需要再动画结束后才恢复
        toImage.alpha = 0
        /// fromView 不需要参与动画
        fromView.alpha = 0

        // 创建背景
        let backgroundView = UIView(frame: container.bounds)
        backgroundView.backgroundColor = detailParticipant.previewDetailBackgroundColor
        backgroundView.alpha = 1

        container.addSubview(backgroundView)

        // 动画主角
        let imageView = MediaClippingView()
        // 既然能拿到 toImage 了就直接使用它了
        imageView.imageView.image = fromImage.imageView.image
        imageView.setImageSize(detailParticipant.mediaOriginalSize ?? fromImage.imageView.image?.size ?? CGSize(width: 100, height: 100))
        imageView.frame = fromImageFrame
        imageView.layer.cornerRadius = fromImage.layer.cornerRadius
        // 重要
        imageView.layoutIfNeeded()
        container.addSubview(imageView)

        let timing = UICubicTimingParameters(
            controlPoint1: CGPoint(x: 0.2, y: 1.0),
            controlPoint2: CGPoint(x: 0.2, y: 1.0)
        )
        let animator = UIViewPropertyAnimator(duration: transitionDuration(using: transitionContext), timingParameters: timing)

        animator.addAnimations {
            backgroundView.alpha = 0
            imageView.frame = toImageFrame
            imageView.layer.cornerRadius = toImage.layer.cornerRadius
        }
        animator.addCompletion { position in
            let success = (position == .end) && !transitionContext.transitionWasCancelled

            imageView.removeFromSuperview()
            backgroundView.removeFromSuperview()

            if success {
                toView.alpha = 1
                toImage.alpha = 1
                toView.transform = .identity
            } else {
                toImage.alpha = 1
                fromView.alpha = 1
                fromImage.alpha = 1
                fromView.transform = .identity
            }

            transitionContext.completeTransition(success)
        }

        animator.startAnimation()
    }

    func pushTransition(using transitionContext: any UIViewControllerContextTransitioning) {
        guard let fromVC = transitionContext.viewController(forKey: .from),
              let fromView = transitionContext.view(forKey: .from),
              let toView = transitionContext.view(forKey: .to),
              let listParticipant = listParticipant,
              let detailParticipant = detailParticipant,
              let toImage = detailParticipant.previewDetailImageView(),
              let toImageFrame = detailParticipant.previewDetailImageViewFrame(),
              let fromImage = listParticipant.previewListActiveImageView(),
              let fromImageFrame = listParticipant.previewListActiveImageViewFrame(),
              let overfayView = detailParticipant.previewDetailOverlayContainer(),
              // 包含 tabbar 与 navbar 的截图
              let shieldView = fromVC.tabBarController?.view.snapshotView(afterScreenUpdates: false),
              let overlaySnapView = overfayView.snapshotView(afterScreenUpdates: true)
        else {
            return transitionContext.completeTransition(false)
        }

        /// 需要覆盖掉系统默认的动画, 它会根据你的动画时间, 执行一个默认的动画, 太讨厌了, 这里我们使用截图法, 全截图
        /// 这个如何恢复呢? fromVC 可能它的tabbar也是隐藏的, fromVC 可能是需要导航栏的, 是在 pop 阶段恢复吗
        /// 目前可以限定 toVC 是不需要 tabbar 与 navbar 的
        fromVC.tabBarController?.tabBar.layer.removeAllAnimations()
        fromVC.navigationController?.navigationBar.layer.removeAllAnimations()
        // 隐藏 tabbar, 避免干扰动画
        fromVC.tabBarController?.tabBar.alpha = 0
        // 隐藏 navigationBar, 避免干扰动画
        fromVC.navigationController?.navigationBar.alpha = 0

        let container = transitionContext.containerView

        let blackBg = UIView(frame: container.bounds)
        blackBg.backgroundColor = detailParticipant.previewDetailBackgroundColor
        container.addSubview(blackBg)
        container.addSubview(shieldView)

        // 后续应该操作 shildView  而不是 fromView 了, 当然两者都只是背景
        let imageView = MediaClippingView()
        // 既然能拿到 toImage 了就直接使用它了
        imageView.imageView.image = toImage.imageView.image
        imageView.setImageSize(detailParticipant.mediaOriginalSize ?? toImage.imageView.image?.size ?? CGSize(width: 100, height: 100))
        imageView.frame = fromImageFrame
        imageView.layer.cornerRadius = fromImage.layer.cornerRadius
        // 重要
        imageView.layoutIfNeeded()
        container.addSubview(imageView)
        container.addSubview(overlaySnapView)

        // 准备初始状态
        toView.alpha = 0
        toImage.alpha = 0
        fromView.alpha = 0
        shieldView.alpha = 1
        overlaySnapView.alpha = 0
        overlaySnapView.frame = container.bounds

        let timing = UICubicTimingParameters(
            controlPoint1: CGPoint(x: 0.3, y: 0.0),
            controlPoint2: CGPoint(x: 0.0, y: 1.0),
        )
        let animator = UIViewPropertyAnimator(duration: transitionDuration(using: transitionContext), timingParameters: timing)

        animator.addAnimations {
            shieldView.alpha = 0
            overlaySnapView.alpha = 1
            imageView.frame = toImageFrame
            imageView.layer.cornerRadius = toImage.layer.cornerRadius
        }
        animator.addCompletion { position in
            let success = (position == .end) && !transitionContext.transitionWasCancelled

            // 还原 tabbar 与 navbar
            fromVC.tabBarController?.tabBar.layer.removeAllAnimations()
            fromVC.navigationController?.navigationBar.layer.removeAllAnimations()
            // 隐藏 tabbar, 避免干扰动画
            fromVC.tabBarController?.tabBar.alpha = 1
            // 隐藏 navigationBar, 避免干扰动画
            fromVC.navigationController?.navigationBar.alpha = 1

            blackBg.removeFromSuperview()
            imageView.removeFromSuperview()
            shieldView.removeFromSuperview()
            overlaySnapView.removeFromSuperview()

            if success {
                toView.alpha = 1
                toImage.alpha = 1
                toView.transform = .identity
                fromView.alpha = 1
            } else {
                fromView.alpha = 1
                fromImage.alpha = 1
                fromView.transform = .identity
            }

            transitionContext.completeTransition(success)
        }
        animator.startAnimation()
    }
}

class MediaPreviewInteractionTransitionAnimator: NSObject, UIViewControllerAnimatedTransitioning {
    struct InteractionTransitionContext {
        let toView: UIView
        let fromView: UIView
        let toImage: UIView
        let toImageFrame: CGRect
        let fromImageFrame: CGRect

        let backgroundView: UIView
        let transitionImageView: MediaClippingView
        let transitionContext: any UIViewControllerContextTransitioning
    }

    weak var listParticipant: MediaPreviewListParticipant?

    weak var detailParticipant: MediaPreviewDetailParticipant?

    var context: InteractionTransitionContext?

    /// 提供给 UIViewControllerAnimatedTransitioning 协议的动画对象, 实际上它没有动画内容
    var propertyAnimator: UIViewPropertyAnimator?

    func transitionDuration(using transitionContext: (any UIViewControllerContextTransitioning)?) -> TimeInterval {
        0.34
    }

    /// 没有被调用, 可能是兼容性的
    func animateTransition(using transitionContext: any UIViewControllerContextTransitioning) {
        interruptibleAnimator(using: transitionContext).startAnimation()
    }

    func interruptibleAnimator(using transitionContext: any UIViewControllerContextTransitioning) -> any UIViewImplicitlyAnimating {
        if let animator = propertyAnimator {
            return animator
        }

        guard
            let detailParticipant = detailParticipant,
            let toVC = transitionContext.viewController(forKey: .to),
            let toView = transitionContext.view(forKey: .to),
            let fromView = transitionContext.view(forKey: .from),
            let fromImage = detailParticipant.previewDetailImageView(),
            let fromImageFrame = detailParticipant.previewDetailImageViewFrame()

        else {
            return UIViewPropertyAnimator(duration: 0, curve: .linear)
        }

        transitionContext.containerView.addSubview(toView)

        guard
            let toImage = listParticipant?.previewListActiveImageView(),
            let toImageFrame = listParticipant?.previewListActiveImageViewFrame()
        else {
            return UIViewPropertyAnimator(duration: 0, curve: .linear)
        }

        toView.alpha = 1
        toImage.alpha = 0

        /// 将背景添加到更上层, 一般覆盖 tabbar 与 navbar
        guard let container = toVC.tabBarController?.view ?? toView.window ?? transitionContext.containerView.window else {
            transitionContext.completeTransition(false)
            return UIViewPropertyAnimator(duration: 0, curve: .linear)
        }

        /// 无需还原的一些行为
        detailParticipant.previewDetailWillBeginPopTransition()

        /// toVC 不动就行, 它的 tabbar navbar 和 alpha 都应该是最终状态
        /// 需要覆盖掉系统默认的动画, 它会根据你的动画时间, 执行一个默认的动画
        /// 这个行为可能是 fromView 的 viewWillDisappear setNavigationBarHidden 触发的
        /// 这里不能猜测 fromView 是不是会调用, 以及是否传递了 animated = true 作为参数, 这里直接禁掉
        toVC.tabBarController?.tabBar.layer.removeAllAnimations()
        toVC.navigationController?.navigationBar.layer.removeAllAnimations()

        // 创建背景
        let backgroundView = UIView(frame: container.bounds)
        backgroundView.backgroundColor = detailParticipant.previewDetailBackgroundColor
        backgroundView.alpha = 1

        container.addSubview(backgroundView)

        // 动画主角
        let imageView = MediaClippingView()
        // 既然能拿到 toImage 了就直接使用它了
        imageView.imageView.image = fromImage.imageView.image
        imageView.setImageSize(detailParticipant.mediaOriginalSize ?? fromImage.imageView.image?.size ?? CGSize(width: 100, height: 100))
        imageView.frame = fromImageFrame
        imageView.layer.cornerRadius = fromImage.layer.cornerRadius
        // 重要
        imageView.layoutIfNeeded()
        container.addSubview(imageView)

        fromView.alpha = 0

        let animator = UIViewPropertyAnimator(duration: transitionDuration(using: transitionContext), curve: .linear)

        animator.addAnimations {
            imageView.alpha = 0.9999
        }

        propertyAnimator = animator

        context = .init(
            toView: toView,
            fromView: fromView,
            toImage: toImage,
            toImageFrame: toImageFrame,
            fromImageFrame: fromImageFrame,
            backgroundView: backgroundView,
            transitionImageView: imageView,
            transitionContext: transitionContext,
        )
        return animator
    }

    /// 手指在屏幕上拖动, 实时触发
    func updateViewPositionWithTranslation(translationY: CGFloat) {
        guard let context else { return }

        let threshold = min(200, context.fromImageFrame.height * 0.3)

        context.backgroundView.alpha = 1 - min(abs(translationY) / threshold, 1)

        context.transitionImageView.transform = CGAffineTransform(translationX: 0, y: translationY)
    }

    func animateResetPosition() {
        guard let context else { return }

        let timing = UISpringTimingParameters(dampingRatio: 1.0)
        let resetAnimator = UIViewPropertyAnimator(duration: 0.4, timingParameters: timing)

        resetAnimator.addAnimations {
            /// 这个地方不过精准, 但是这样也还行?
            context.backgroundView.alpha = 1
            context.transitionImageView.transform = .identity
        }

        resetAnimator.addCompletion { [weak self] _ in
            context.toImage.alpha = 1
            context.fromView.alpha = 1
            context.toView.removeFromSuperview()
            context.backgroundView.removeFromSuperview()
            context.transitionImageView.removeFromSuperview()
            context.transitionContext.completeTransition(false)
            self?.context = nil
            self?.propertyAnimator?.finishAnimation(at: .current)
            self?.propertyAnimator = nil
        }
        resetAnimator.startAnimation()
    }

    func animateCompletion(onCompletion: @escaping () -> Void) {
        guard let context, let currentFrame = context.transitionImageView.layer.presentation()?.frame else { return }

        CATransaction.begin()
        CATransaction.setDisableActions(true)
        context.transitionImageView.transform = .identity // 清除 transform
        context.transitionImageView.frame = currentFrame // 补偿位置，视觉上不动
        CATransaction.commit()

        let timing = UISpringTimingParameters(dampingRatio: 0.85)
        let finalAnimator = UIViewPropertyAnimator(duration: 0.4, timingParameters: timing)

        finalAnimator.addAnimations {
            /// 这里应该已经到 0 了
            context.backgroundView.alpha = 0
            context.transitionImageView.frame = context.toImageFrame
        }

        finalAnimator.addCompletion { [weak self] _ in
            context.toImage.alpha = 1
            context.fromView.removeFromSuperview()
            context.backgroundView.removeFromSuperview()
            context.transitionImageView.removeFromSuperview()
            context.transitionContext.completeTransition(true)
            self?.context = nil
            self?.propertyAnimator?.finishAnimation(at: .current)
            self?.propertyAnimator = nil
            onCompletion()
        }
        finalAnimator.startAnimation()
    }
}
