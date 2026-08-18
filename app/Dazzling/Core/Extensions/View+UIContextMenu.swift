//
//  Created by Nupzil on 2026/4/17.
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

import SwiftUI
import UIKit

struct UIContextMenuBridge<Content: View>: UIViewRepresentable {
    var cornerRadius: CGFloat
    var menuProvider: () -> UIMenu
    var previewProvider: () -> Content

    func makeUIView(context: Context) -> UIView {
        let view = UIView(frame: .zero)
        view.backgroundColor = .clear
        let interaction = UIContextMenuInteraction(delegate: context.coordinator)
        view.addInteraction(interaction)
        return view
    }

    func updateUIView(_ uiView: UIView, context: Context) {
        context.coordinator.bridge = self
    }

    func makeCoordinator() -> Coordinator {
        Coordinator(self)
    }

    class Coordinator: NSObject, UIContextMenuInteractionDelegate {
        var bridge: UIContextMenuBridge
        var menuGroups: [UIMenuElement] = []

        init(_ bridge: UIContextMenuBridge) {
            self.bridge = bridge
        }

        func contextMenuInteraction(_ interaction: UIContextMenuInteraction, configurationForMenuAtLocation location: CGPoint) -> UIContextMenuConfiguration? {
            guard let sourceView = interaction.view?.superview else { return nil }

            return UIContextMenuConfiguration(
                identifier: nil,
                previewProvider: { [weak self] in
                    guard let self = self else { return nil }
                    let vc = UIHostingController(rootView: self.bridge.previewProvider())
                    vc.view.backgroundColor = .clear
                    vc.preferredContentSize = sourceView.bounds.size
                    return vc
                },
                actionProvider: { [weak self] _ in self?.bridge.menuProvider() }
            )
        }

        func contextMenuInteraction(_ interaction: UIContextMenuInteraction, previewForHighlightingMenuWithConfiguration configuration: UIContextMenuConfiguration) -> UITargetedPreview? {
            guard let view = interaction.view else { return nil }

            let parameters = UIPreviewParameters()
            parameters.backgroundColor = .clear
            parameters.visiblePath = UIBezierPath(roundedRect: view.bounds, cornerRadius: bridge.cornerRadius)

            return UITargetedPreview(view: view, parameters: parameters)
        }
    }
}

struct UIKitContextMenuModifier<Preview: View>: ViewModifier {
    var cornerRadius: CGFloat
    let preview: () -> Preview
    let menuProvider: () -> UIMenu

    func body(content: Content) -> some View {
        content
            .overlay(
                UIContextMenuBridge(cornerRadius: cornerRadius, menuProvider: menuProvider, previewProvider: preview)
            )
    }
}

extension View {
    func uiContextMenu(cornerRadius: CGFloat = 14, menuProvider: @escaping () -> UIMenu) -> some View {
        /// 简直是有些魔法了, 我原本感觉 Swift 的泛型就有些魔法的, 现在更神奇了, 此处传递 self 是可以跑的
        /// 但是在 CustomContextMenuModifier 内部使用 content 却是不行的, 明明它们应该是同一个, 听 ChatGPT 和 Gemini 解释了半天
        /// 也不是很明白, 涉及什么类型擦除什么其他的吧, 反正现在能跑了
        ///
        /// 我为什么需要这样费力气的包一层呢, 因为默认的 previewProvider 它存在一些避让逻辑, menu 可能出现在下方也可能出现在上方
        /// 但是我传递一个普通的 UIViewController 作为 preview 却能够实现我想要的: menu 自己固定在下方, preview 自己尝试移动以保证空间
        return modifier(UIKitContextMenuModifier(cornerRadius: cornerRadius, preview: { self }, menuProvider: menuProvider))
    }
}
