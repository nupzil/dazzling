//
//  Created by Nupzil on 2026/4/13.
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

final class SmoothTransitionManager: NSObject {
    private var isInteractive = false

    enum SmoothTransitionStyle {
        case stage // 舞台焦点流 (默认推荐)
        case immersion // 沉浸式浮现
        case cardLift // 卡片式提拉

        // 映射到具体的实现对象
        var animator: SmoothTransitionAnimatorProtocol {
            switch self {
            case .stage: return StageAnimatorStrategy()
            case .immersion: return ImmersionAnimatorStrategy()
            case .cardLift: return CardLiftAnimatorStrategy()
            }
        }
    }

    var currentStrategy: SmoothTransitionStyle = .stage

    private let gestureIdentifier = "com.smooth.edgePan"

    private var interactionController: UIPercentDrivenInteractiveTransition?

    func bind(to navigationController: UINavigationController) {
        if navigationController.delegate === self { return }

        navigationController.delegate = self

        // 绑定侧滑手势
        let edgePan = UIScreenEdgePanGestureRecognizer(target: self, action: #selector(handleEdgePan(_:)))
        edgePan.edges = .left
        navigationController.view.addGestureRecognizer(edgePan)

        // 关键：禁用系统自带的手势代理，避免冲突
        navigationController.interactivePopGestureRecognizer?.isEnabled = false
    }

    @objc private func handleEdgePan(_ gesture: UIScreenEdgePanGestureRecognizer) {
        guard let view = gesture.view else { return }
        // 获取导航控制器（gesture.view 是 navigationController.view）
        guard let nav = view.next as? UINavigationController else { return }

        let translation = gesture.translation(in: view)
        // 计算滑动百分比
        let progress = max(0, min(1, translation.x / view.bounds.width))

        switch gesture.state {
        case .began:
            isInteractive = true
            interactionController = UIPercentDrivenInteractiveTransition()
            // 触发 pop 操作，这会回调代理方法 animationControllerFor
            nav.popViewController(animated: true)

        case .changed:
            interactionController?.update(progress)

        case .ended, .cancelled:
            isInteractive = false
            // 判定：滑动超过 35% 或者 滑动速度足够快，则视为完成
            let velocity = gesture.velocity(in: view).x
            if progress > 0.35 || velocity > 600 {
                interactionController?.finish()
            } else {
                interactionController?.cancel()
            }
            interactionController = nil

        default:
            isInteractive = false
            interactionController?.cancel()
            interactionController = nil
        }
    }
}

extension SmoothTransitionManager: UINavigationControllerDelegate {
    func navigationController(
        _ navigationController: UINavigationController,
        animationControllerFor operation: UINavigationController.Operation,
        from fromVC: UIViewController,
        to toVC: UIViewController
    ) -> UIViewControllerAnimatedTransitioning? {
        if operation == .none { return nil }
        return BaseSmoothDriver(operation: operation, strategy: currentStrategy.animator)
    }

    func navigationController(
        _ navigationController: UINavigationController,
        interactionControllerFor animationController: UIViewControllerAnimatedTransitioning
    ) -> UIViewControllerInteractiveTransitioning? {
        // 如果当前是手势触发的，则返回 interactionController
        return isInteractive ? interactionController : nil
    }
}

struct SmoothTransitionContext {
    let isPush: Bool
    let toView: UIView
    let fromView: UIView
    let container: UIView
    /// 对 fromView 的截图包含 tabbar 和 navbar 只在需要处理 tabbar 的情况下存在值, 此时应该只操作 shieldView 不需要处理 fromView 了
    let shieldView: UIView?
}

/// 动画实现协议：只关注视图之间的位移和缩放逻辑
protocol SmoothTransitionAnimatorProtocol {
    var duration: TimeInterval { get }
    func prepare(context: SmoothTransitionContext)
    func completion(context: SmoothTransitionContext, finished: Bool)
    func makeAnimator(context: SmoothTransitionContext) -> UIViewPropertyAnimator
}

/// 目前 push 时 tabbar 会跟随 fromView 动画, pop 时限定死了是淡入的, 如果有需要再重新从协议上添加新的支持, 现在先不管
final class BaseSmoothDriver: NSObject, UIViewControllerAnimatedTransitioning {
    let operation: UINavigationController.Operation
    let animatorStrategy: SmoothTransitionAnimatorProtocol

    init(operation: UINavigationController.Operation, strategy: SmoothTransitionAnimatorProtocol) {
        self.operation = operation
        self.animatorStrategy = strategy
    }

    func transitionDuration(using transitionContext: UIViewControllerContextTransitioning?) -> TimeInterval {
        return animatorStrategy.duration
    }

    func animateTransition(using transitionContext: UIViewControllerContextTransitioning) {
        guard let fromVC = transitionContext.viewController(forKey: .from),
              let toVC = transitionContext.viewController(forKey: .to),
              let fromView = transitionContext.view(forKey: .from),
              let toView = transitionContext.view(forKey: .to)
        else {
            return transitionContext.completeTransition(false)
        }

        // 清除系统干扰
        // 需要观察 navbar 与 tabbar 的干扰
        fromVC.tabBarController?.tabBar.layer.removeAllAnimations()
        fromVC.navigationController?.navigationBar.layer.removeAllAnimations()
        let container = transitionContext.containerView
        

        let isPush = operation == .push

        if isPush {
            container.addSubview(toView)
        } else {
            container.insertSubview(toView, belowSubview: fromView)
        }

        toView.frame = transitionContext.finalFrame(for: toVC)

        var tabBar: UITabBar?
        var shieldView: UIView?

        if isPush {
            if toVC.hidesBottomBarWhenPushed {
                tabBar = fromVC.tabBarController?.tabBar
                let rootView = fromVC.tabBarController?.view ?? fromView
                shieldView = rootView.snapshotView(afterScreenUpdates: false)
                // 隐藏, 避免干扰动画
                tabBar?.alpha = 0
            }

        } else {
            if !toVC.hidesBottomBarWhenPushed {
                tabBar = toVC.tabBarController?.tabBar
                // pop 时准备淡入
                tabBar?.alpha = 0
            }
        }

        if let shield = shieldView {
            shield.alpha = 1
            shield.frame = container.bounds
            container.addSubview(shield)
            container.bringSubviewToFront(toView)
        }

        let context = SmoothTransitionContext(
            isPush: isPush,
            toView: toView,
            fromView: fromView,
            container: container,
            shieldView: shieldView
        )

        animatorStrategy.prepare(context: context)

        let animator = animatorStrategy.makeAnimator(context: context)

        if let tabBar, !isPush {
            // tabbar 的淡入
            animator.addAnimations {
                tabBar.alpha = 1
            }
        }

        animator.addCompletion { [weak self] position in
            let success = (position == .end) && !transitionContext.transitionWasCancelled

            let finalVC = success ? toVC : fromVC

            if let tbc = finalVC.tabBarController {
                let shouldHide = finalVC.hidesBottomBarWhenPushed
                tbc.tabBar.alpha = shouldHide ? 0 : 1
                // 额外层级保障：有些边缘情况需要 layer 级别的锁定
                tbc.tabBar.layer.opacity = shouldHide ? 0 : 1
            }

            if success {
                fromView.removeFromSuperview()
            } else {
                toView.removeFromSuperview()
                fromView.alpha = 1
                fromView.transform = .identity
            }

            // 👉 清理 snapshot
            shieldView?.removeFromSuperview()

            // 👉 防御性重置（避免脏状态）
            toView.transform = .identity
            toView.alpha = 1

            fromView.transform = .identity
            fromView.alpha = 1

            transitionContext.completeTransition(success)
            self?.animatorStrategy.completion(context: context, finished: success)
        }

        animator.startAnimation()
    }
}

/// "The Stage" (舞台焦点流 - 我最推荐)
/// 这是目前主流大厂（如小红书、得物、Music）最常用的高级转场。
/// 它模拟了一个舞台效果：旧页面（Shield）向后缩进并变暗，新页面（ToView）从微缩状态向前放大并淡入。
/// 这种效果非常稳定，且能极好地掩盖 TabBar 的切换
struct StageAnimatorStrategy: SmoothTransitionAnimatorProtocol {
    let duration: TimeInterval = 0.4

    func prepare(context: SmoothTransitionContext) {
        if context.isPush {
            // 新页面初始：略大 + 透明
            context.toView.transform = CGAffineTransform(scaleX: 1.05, y: 1.05)
            context.toView.alpha = 0
        } else {
            // Pop时底层页面：从缩小的状态准备恢复
            context.toView.transform = CGAffineTransform(scaleX: 0.92, y: 0.92)
            context.toView.alpha = 0.6
        }
    }

    func makeAnimator(context: SmoothTransitionContext) -> UIViewPropertyAnimator {
        // 使用阻尼曲线，让动画有“重量感”
        let timing = UICubicTimingParameters(
            controlPoint1: CGPoint(x: 0.2, y: 1.0),
            controlPoint2: CGPoint(x: 0.2, y: 1.0)
        )
        let animator = UIViewPropertyAnimator(duration: duration, timingParameters: timing)

        animator.addAnimations {
            if context.isPush {
                context.toView.transform = .identity
                context.toView.alpha = 1
                // 旧页面向深处压入
                context.shieldView?.transform = CGAffineTransform(scaleX: 0.92, y: 0.92)
                context.shieldView?.alpha = 0.5
            } else {
                // 当前页面向外扩散淡出
                context.fromView.transform = CGAffineTransform(scaleX: 1.05, y: 1.05)
                context.fromView.alpha = 0
                // 底层页面恢复
                context.toView.transform = .identity
                context.toView.alpha = 1
            }
        }
        return animator
    }

    func completion(context: SmoothTransitionContext, finished: Bool) {}
}

/// "The Immersion Pop" (沉浸式浮现)
/// 这种风格常见于展示类、相册类 App。它不强调剧烈的位移，而是强调**“浮动”**。
/// 新页面伴随轻微的 Y 轴上浮，而背景页保持静止或仅有极细微的缩放。这种动画对用户眼睛的负担最小，看起来非常高级。
struct ImmersionAnimatorStrategy: SmoothTransitionAnimatorProtocol {
    let duration: TimeInterval = 0.35

    func prepare(context: SmoothTransitionContext) {
        if context.isPush {
            // 从下方一点点浮上来，不缩放
            context.toView.transform = CGAffineTransform(translationX: 0, y: 30)
            context.toView.alpha = 0
        } else {
            context.toView.alpha = 0.8 // 背景直接在那等着
        }
    }

    func makeAnimator(context: SmoothTransitionContext) -> UIViewPropertyAnimator {
        let animator = UIViewPropertyAnimator(duration: duration, dampingRatio: 1.0)

        animator.addAnimations {
            if context.isPush {
                context.toView.transform = .identity
                context.toView.alpha = 1
                // 背景只是变淡，不动
                context.shieldView?.alpha = 0.3
            } else {
                context.fromView.transform = CGAffineTransform(translationX: 0, y: 30)
                context.fromView.alpha = 0
                context.toView.alpha = 1
            }
        }
        return animator
    }

    func completion(context: SmoothTransitionContext, finished: Bool) {}
}

/// 3. "The Card Lift" (卡片式提拉)
/// 这是一种模仿物理卡片堆叠的效果。新页面像一张从下方抽出来的卡片，覆盖在旧页面上。
/// 背景页不仅缩放，还会配合圆角的变化（如果开启），是非常现代的交互体验。
struct CardLiftAnimatorStrategy: SmoothTransitionAnimatorProtocol {
    let duration: TimeInterval = 0.45

    func prepare(context: SmoothTransitionContext) {
        if context.isPush {
            // 初始在屏幕下方一点，缩放 0.95
            context.toView.transform = CGAffineTransform(translationX: 0, y: 50).scaledBy(x: 0.95, y: 0.95)
            context.toView.alpha = 0
            // 模拟卡片圆角（可选）
            context.toView.layer.cornerRadius = 20
            context.toView.clipsToBounds = true
        } else {
            context.toView.transform = CGAffineTransform(scaleX: 0.9, y: 0.9)
            context.toView.alpha = 0.5
        }
    }

    func makeAnimator(context: SmoothTransitionContext) -> UIViewPropertyAnimator {
        let animator = UIViewPropertyAnimator(duration: duration, dampingRatio: 0.8)

        animator.addAnimations {
            if context.isPush {
                context.toView.transform = .identity
                context.toView.alpha = 1
                context.toView.layer.cornerRadius = 0 // 展开到全屏

                context.shieldView?.transform = CGAffineTransform(scaleX: 0.9, y: 0.9)
                context.shieldView?.alpha = 0.6
            } else {
                context.fromView.transform = CGAffineTransform(translationX: 0, y: 50).scaledBy(x: 0.95, y: 0.95)
                context.fromView.alpha = 0
                context.toView.transform = .identity
                context.toView.alpha = 1
            }
        }
        return animator
    }

    func completion(context: SmoothTransitionContext, finished: Bool) {
        context.toView.layer.cornerRadius = 0 // 确保状态恢复
    }
}
