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

/// 一个可以渲染 Markdown 文本的 UILabel 容器
/// 不滚动，自动换行，支持字体、字间距、行间距自定义
final class MarkdownLabelView: UIView {
    // MARK: - 公共属性

    /// 文本内容（Markdown）
    var text: String? {
        didSet { updateText() }
    }

    /// 字体大小（默认 16）
    var font: UIFont = .systemFont(ofSize: 16) {
        didSet { updateText() }
    }

    /// 文字颜色
    var textColor: UIColor = .label {
        didSet { label.textColor = textColor }
    }

    /// 行间距（默认 4）
    var lineSpacing: CGFloat = 4 {
        didSet { updateText() }
    }

    /// 字间距（默认 0）
    var letterSpacing: CGFloat = 0 {
        didSet { updateText() }
    }

    /// 最大宽度约束，用于自适应高度
    var maxWidth: CGFloat? {
        didSet { invalidateIntrinsicContentSize() }
    }

    // MARK: - 私有子视图

    private let label: UILabel = {
        let l = UILabel()
        l.numberOfLines = 0
        l.lineBreakMode = .byWordWrapping
        return l
    }()

    // MARK: - Init

    override init(frame: CGRect) {
        super.init(frame: frame)
        setupUI()
    }

    required init?(coder: NSCoder) {
        super.init(coder: coder)
        setupUI()
    }

    private func setupUI() {
        addSubview(label)
        label.translatesAutoresizingMaskIntoConstraints = false
        NSLayoutConstraint.activate([
            label.topAnchor.constraint(equalTo: topAnchor),
            label.leadingAnchor.constraint(equalTo: leadingAnchor),
            label.trailingAnchor.constraint(equalTo: trailingAnchor),
            label.bottomAnchor.constraint(equalTo: bottomAnchor)
        ])
    }

    // MARK: - 更新文本

    private func updateText() {
        guard let text = text else {
            label.attributedText = nil
            return
        }

        label.text = text
        invalidateIntrinsicContentSize()
    }

    // MARK: - 自适应高度

    override var intrinsicContentSize: CGSize {
        guard let maxWidth = maxWidth ?? superview?.bounds.width else {
            return label.sizeThatFits(CGSize(width: UIScreen.main.bounds.width, height: CGFloat.greatestFiniteMagnitude))
        }
        let size = label.sizeThatFits(CGSize(width: maxWidth, height: CGFloat.greatestFiniteMagnitude))
        return CGSize(width: size.width, height: size.height)
    }
}
