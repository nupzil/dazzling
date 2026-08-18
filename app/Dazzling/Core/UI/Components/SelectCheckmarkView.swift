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

class SelectCheckmarkView: UIView {
    
    // MARK: - Subviews
    private let backgroundCircleView: UIView = {
        let view = UIView()
        // 1. 设置半透明背景（类似相册的默认未选中状态背景）
        view.backgroundColor = UIColor.black.withAlphaComponent(0.4)
        view.isUserInteractionEnabled = false
        return view
    }()
    
    private let checkmarkImageView: UIImageView = {
        let iv = UIImageView()
        // 2. 使用最纯粹的 checkmark，不要 circle.fill 版本
        let config = UIImage.SymbolConfiguration(pointSize: 12, weight: .bold, scale: .small)
        iv.image = UIImage(systemName: "checkmark", withConfiguration: config)
        // 3. 强制设为白色
        iv.tintColor = .white
        iv.contentMode = .center
        return iv
    }()
    
    // MARK: - Properties
    /// 控制选中状态，改变背景色
    var isSelected: Bool = false {
        didSet {
            updateVisualState(animated: true)
        }
    }
    
    /// 选中的主色调（比如你 Dazzling App 的 AccentColor）
    var selectedTintColor: UIColor = .systemBlue {
        didSet {
            if isSelected { updateVisualState(animated: false) }
        }
    }

    // MARK: - Init
    override init(frame: CGRect) {
        super.init(frame: frame)
        setupUI()
    }
    
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }
    
    // MARK: - Setup
    private func setupUI() {
        self.isUserInteractionEnabled = false
        self.backgroundColor = .clear
        
        addSubview(backgroundCircleView)
        backgroundCircleView.addSubview(checkmarkImageView)
        
        backgroundCircleView.translatesAutoresizingMaskIntoConstraints = false
        checkmarkImageView.translatesAutoresizingMaskIntoConstraints = false
        
        // AutoLayout: 让背景圆圈充满自己，checkmark 居中
        NSLayoutConstraint.activate([
            backgroundCircleView.topAnchor.constraint(equalTo: self.topAnchor),
            backgroundCircleView.leadingAnchor.constraint(equalTo: self.leadingAnchor),
            backgroundCircleView.trailingAnchor.constraint(equalTo: self.trailingAnchor),
            backgroundCircleView.bottomAnchor.constraint(equalTo: self.bottomAnchor),
            
            checkmarkImageView.centerXAnchor.constraint(equalTo: backgroundCircleView.centerXAnchor),
            checkmarkImageView.centerYAnchor.constraint(equalTo: backgroundCircleView.centerYAnchor)
        ])
    }
    
    // MARK: - Layout
    override func layoutSubviews() {
        super.layoutSubviews()
        // 4. 关键点：保持完美的圆形
        backgroundCircleView.layer.cornerRadius = bounds.width / 2
        backgroundCircleView.layer.masksToBounds = true
    }
    
    // MARK: - Visual Update
    private func updateVisualState(animated: Bool) {
        let animations = {
            if self.isSelected {
                // 5. 选中状态：背景变成实心主色
                self.backgroundCircleView.backgroundColor = self.selectedTintColor
                self.checkmarkImageView.alpha = 1.0
            } else {
                // 6. 未选中状态：背景半透明黑色
                self.backgroundCircleView.backgroundColor = UIColor.black.withAlphaComponent(0.4)
                // 或者更像相册一点：未选中时不显示对钩，只显示半透明圆圈
                self.checkmarkImageView.alpha = 0.0
            }
        }
        
        if animated {
            UIView.animate(withDuration: 0.2, animations: animations)
        } else {
            animations()
        }
    }
}
