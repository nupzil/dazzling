//
//  Created by Nupzil on 2026/4/4.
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

/// 💡 定义按钮在媒体流中的角色
enum MediaToolbarRole {
    case functional // 依赖选中项：如删除、分享、移动（无选中时禁用）
    case global // 全局可用：如全选、取消、排序
}

class MediaBarButtonItem: UIBarButtonItem {
    var role: MediaToolbarRole = .global

    /// 💡 极简初始化：支持闭包 Action 和角色设定
    convenience init(title: String? = nil, image: UIImage? = nil, role: MediaToolbarRole = .functional, action: ((UIBarButtonItem) -> Void)? = nil) {
        let uiAction: UIAction?
        if let action = action {
            uiAction = UIAction { actionIdentifier in
                // 此时 actionIdentifier.sender 就是这个 item
                if let item = actionIdentifier.sender as? UIBarButtonItem {
                    action(item)
                }
            }
        } else {
            uiAction = nil
        }

        if let image = image {
            self.init(image: image, primaryAction: uiAction)
        } else {
            self.init(title: title, primaryAction: uiAction)
        }

        self.role = role
    }
}
