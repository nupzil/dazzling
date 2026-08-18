//
//  Created by Nupzil on 2026/3/29.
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

/// 类似文本的流式 hashtag 布局
/// 1. 可单独点击
/// 2. 全部展开，禁止滚动
/// 3. 默认所有 hashtag 合法：长度不超过1屏，中间无空格
class HashtagFlowView: UIView, UITextViewDelegate {
    private let textView = UITextView()
    
    // 配置项
    var lineSpacing: CGFloat = 8
    var itemSpacing: String = "  "
    var hashtagColor = UIColor.systemBlue
    var hashtagFont = UIFont.systemFont(ofSize: 14, weight: .medium)
    
    // 点击回调
    var onHashtagTap: ((String) -> Void)?

    override init(frame: CGRect) {
        super.init(frame: frame)
        setupUI()
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    private func setupUI() {
        // 1. 配置 TextView 基础属性
        textView.isEditable = false
        // 关键：禁用滚动以自适应高度
        textView.isScrollEnabled = false
        // 必须为 true 才能触发 link 点击
        textView.isSelectable = true
        textView.backgroundColor = .clear
        textView.textContainerInset = .zero
        textView.delaysContentTouches = false
        textView.textContainer.lineFragmentPadding = 0
        textView.delegate = self
        
        // 2. 禁用所有默认的文本交互（如选择、复制菜单），只保留链接点击
        textView.isUserInteractionEnabled = true
        
        addSubview(textView)
        textView.translatesAutoresizingMaskIntoConstraints = false
        NSLayoutConstraint.activate([
            textView.topAnchor.constraint(equalTo: topAnchor),
            textView.bottomAnchor.constraint(equalTo: bottomAnchor),
            textView.leadingAnchor.constraint(equalTo: leadingAnchor),
            textView.trailingAnchor.constraint(equalTo: trailingAnchor)
        ])
    }
    
    override func canPerformAction(_ action: Selector, withSender sender: Any?) -> Bool {
        return false
    }

    /// 渲染标签数据
    func setHashtags(_ tags: [String]) {
        let style = NSMutableParagraphStyle()
        style.lineSpacing = lineSpacing
        // 使用 .byWordWrapping 配合无空格字符串，确保标签作为一个整体换行，不从中间断开
        style.lineBreakMode = .byWordWrapping

        let attributedString = NSMutableAttributedString()
        
        for (index, tag) in tags.enumerated() {
            // 构造显示文本：#Tag
            let displayText = "#\(tag)"
            
            let attrTag = NSAttributedString(string: displayText, attributes: [
                .font: hashtagFont,
                .foregroundColor: hashtagColor,
                // 使用自定义 scheme 存储 tag 内容
                .link: "hashtag://\(tag)",
                .paragraphStyle: style
            ])
            
            attributedString.append(attrTag)
            
            // 添加标签间的间距（非链接部分）
            if index < tags.count - 1 {
                attributedString.append(NSAttributedString(string: itemSpacing, attributes: [
                    .font: hashtagFont,
                    .paragraphStyle: style
                ]))
            }
        }
        
        textView.attributedText = attributedString
        
        // 自定义链接点击时的外观（去除默认下划线）
        textView.linkTextAttributes = [
            .foregroundColor: hashtagColor
        ]
    }

    // MARK: - UITextViewDelegate

    func textView(_ textView: UITextView, primaryActionFor textItem: UITextItem, defaultAction: UIAction) -> UIAction? {
        // 检查点击的是否是链接
        if case .link(let url) = textItem.content, url.scheme == "hashtag" {
            let tagName = url.absoluteString
                .replacingOccurrences(of: "hashtag://", with: "")
                .removingPercentEncoding
            
            if let tagName {
                // 执行你的点击回调
                onHashtagTap?(tagName)
                    
                // 返回一个空的 UIAction，或者返回 nil 并手动处理
                // 这里我们返回 nil 告诉系统我们已经处理了点击，不需要执行默认操作（如打开 Safari）
                return UIAction { _ in }
            }
        }
        return defaultAction
    }
}

