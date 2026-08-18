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

final class LibraryContextMenuAdapter {
    func create() -> UIMenu {
        let share = UIAction(title: "收藏", image: UIImage(systemName: "square.and.arrow.up")) { _ in
            //
        }
        let share2 = UIAction(title: "分享", image: UIImage(systemName: "square.and.arrow.up")) { _ in
            //
        }
        let share3 = UIAction(title: "添加到相册", image: UIImage(systemName: "square.and.arrow.up")) { _ in
            //
        }
        let share4 = UIAction(title: "添加标签", image: UIImage(systemName: "square.and.arrow.up")) { _ in
            //
        }
        let share5 = UIAction(title: "选择", image: UIImage(systemName: "square.and.arrow.up")) { _ in
            //
        }
        let delete6 = UIAction(title: "删除", image: UIImage(systemName: "trash"), attributes: .destructive) { _ in
            //
        }
        return UIMenu(title: "", children: [
            share,
            share2,
            share3,
            share4,
            share5,
            delete6
        ])
    }
}
