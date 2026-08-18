//
//  Created by Nupzil on 2026/4/5.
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

class PinchScaleHandler {
    private var lastScale: CGFloat = 1.0
    private let threshold: CGFloat = 0.3 // 缩放阈值，防止太灵敏
    
    // 回调给外部：是否放大，以及缩放百分比（可选，用于做实时动画）
    var onStepTriggered: ((_ isZoomingIn: Bool) -> Void)?

    func handle(_ gesture: UIPinchGestureRecognizer) {
        switch gesture.state {
        case .began:
            lastScale = 1.0
        case .changed:
            let diff = gesture.scale - lastScale
            
            // 只有当捏合跨度超过阈值时才触发
            if abs(diff) > threshold {
                let isZoomingIn = diff > 0
                onStepTriggered?(isZoomingIn)
                
                // 关键：触发后重置基准线，允许在同一次手势中连续跳级
                lastScale = gesture.scale
                
                // 震动反馈
                UIImpactFeedbackGenerator(style: .light).impactOccurred()
            }
        default:
            break
        }
    }
}
