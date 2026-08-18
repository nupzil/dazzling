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


extension UIControl {
    /// 泛型版本，直接返回对应的控件类型
    func on<T: UIControl>(_ event: UIControl.Event, handler: @escaping (T) -> Void) {
        self.addAction(UIAction { action in
            if let sender = action.sender as? T {
                handler(sender)
            }
        }, for: event)
    }
}


extension UIStackView {
    /// 快速创建 StackView
    static func make(
        axis: NSLayoutConstraint.Axis = .horizontal,
        spacing: CGFloat = 0,
        alignment: UIStackView.Alignment = .fill,
        distribution: UIStackView.Distribution = .fill,
        margins: UIEdgeInsets? = nil
    ) -> UIStackView {
        let stack = UIStackView()
        stack.axis = axis
        stack.spacing = spacing
        stack.alignment = alignment
        stack.distribution = distribution
        if let margins = margins {
            stack.isLayoutMarginsRelativeArrangement = true
            stack.layoutMargins = margins
        }
        return stack
    }

    /// 批量添加视图
    func addArrangedSubviews(_ views: [UIView]) {
        views.forEach { addArrangedSubview($0) }
    }
}


extension UIButton {
    static func create(
        systemName: String? = nil,
        title: String? = nil,
        color: UIColor = .white,
        fontSize: CGFloat = 16,
        weight: UIImage.SymbolWeight = .regular,
        action: (() -> Void)? = nil
    ) -> UIButton {
        var config = UIButton.Configuration.plain()
        if let systemName = systemName {
            config.image = UIImage(systemName: systemName)
            config.preferredSymbolConfigurationForImage = .init(pointSize: fontSize, weight: weight)
        }
        config.title = title
        config.baseForegroundColor = color
        
        let button = UIButton(configuration: config)
        if let action = action {
            button.addAction(UIAction { _ in action() }, for: .primaryActionTriggered)
        }
        return button
    }
}

extension UILabel {
    static func make(
        text: String? = nil,
        font: UIFont = .systemFont(ofSize: 14),
        color: UIColor = .white,
        alignment: NSTextAlignment = .left,
        numberOfLines: Int = 1
    ) -> UILabel {
        let label = UILabel()
        label.text = text
        label.font = font
        label.textColor = color
        label.textAlignment = alignment
        label.numberOfLines = numberOfLines
        return label
    }
    
    /// 设置行间距（常见需求）
    func setLineSpacing(_ spacing: CGFloat) {
        guard let text = text else { return }
        let attributedString = NSMutableAttributedString(string: text)
        let style = NSMutableParagraphStyle()
        style.lineSpacing = spacing
        style.alignment = self.textAlignment
        attributedString.addAttribute(.paragraphStyle, value: style, range: NSMakeRange(0, text.count))
        self.attributedText = attributedString
    }
}
