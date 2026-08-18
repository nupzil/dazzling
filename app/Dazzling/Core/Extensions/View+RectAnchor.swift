//
//  Created by Nupzil on 2026/4/22.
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

struct RectAnchorBridge: UIViewRepresentable {
    let onRectUpdate: (CGRect) -> Void

    func makeUIView(context: Context) -> UIView {
        let view = UIView()
        view.backgroundColor = .clear
        view.isUserInteractionEnabled = false
        return view
    }

    func updateUIView(_ uiView: UIView, context: Context) {
        onRectUpdate(uiView.convert(uiView.bounds, to: nil))
    }
}

struct RectAnchorModifier: ViewModifier {
    let onUpdate: (CGRect) -> Void

    func body(content: Content) -> some View {
        content
            .background(
                RectAnchorBridge(onRectUpdate: onUpdate)
            )
    }
}

extension View {
    /// 实时同步当前视图在屏幕窗口中的绝对坐标（常用于 UIKit 混编转场动画）
    ///
    /// - Important:
    ///   1. 性能提示：本方法在布局更新时触发频率较高，内部未做坐标比对过滤。建议使用方在闭包内进行 `oldRect != newRect` 的判断，以避免冗余的业务逻辑处理。
    ///   2. 线程说明：回调在主线程触发。如果闭包内仅进行数据存储（如写入字典），性能开销极低；若涉及 UI 刷新，请确保不要引起布局死循环。
    ///   3. 转场就绪判定：在 Pop 转场场景下，可通过检查返回的 `rect` 是否与窗口边界有交集来确定目标 View 是否已渲染就绪：
    ///      `let isReady = window.bounds.intersects(rect) && rect.width > 0`
    ///
    /// - Parameter perform: 坐标更新后的回调，返回当前视图在窗口坐标系中的 CGRect
    func onSyncRect(perform: @escaping (CGRect) -> Void) -> some View {
        modifier(RectAnchorModifier(onUpdate: perform))
    }
}
