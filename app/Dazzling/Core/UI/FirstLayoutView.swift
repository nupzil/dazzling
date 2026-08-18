//
//  Created by Nupzil on 2026/3/30.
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

protocol FirstLayoutExecutable: AnyObject {
    typealias LayoutCallback = () -> Void

    var hasCompletedInitialLayout: Bool { get set }
    var pendingLayoutCallbacks: [LayoutCallback] { get set }

    func triggerFirstLayoutIfNeeded(isValid: Bool)
    func onFirstLayout(_ callback: @escaping LayoutCallback)
}

extension FirstLayoutExecutable {
    func triggerFirstLayoutIfNeeded(isValid: Bool) {
        guard isValid, !hasCompletedInitialLayout else { return }

        pendingLayoutCallbacks.forEach { $0() }
        pendingLayoutCallbacks.removeAll()
        hasCompletedInitialLayout = true
    }

    func onFirstLayout(_ callback: @escaping LayoutCallback) {
        if hasCompletedInitialLayout {
            callback()
        } else {
            pendingLayoutCallbacks.append(callback)
        }
    }
}

class FirstLayoutView: UIView, FirstLayoutExecutable {
    var hasCompletedInitialLayout: Bool

    var pendingLayoutCallbacks: [LayoutCallback]

    override init(frame: CGRect) {
        self.hasCompletedInitialLayout = false
        self.pendingLayoutCallbacks = []
        super.init(frame: frame)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func layoutSubviews() {
        super.layoutSubviews()
        triggerFirstLayoutIfNeeded(isValid: !bounds.isEmpty)
    }
}

class FirstLayoutViewController: UIViewController, FirstLayoutExecutable {
    var hasCompletedInitialLayout: Bool = false

    var pendingLayoutCallbacks: [LayoutCallback] = []

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        triggerFirstLayoutIfNeeded(isValid: !view.bounds.isEmpty)
    }
}
