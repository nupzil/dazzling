//
//  Created by Nupzil on 2026/3/27.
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

import SnapKit
import UIKit

enum PipStatus {
    case active, stashed, inactive
}

final class MediaNavigationBar: UIView {
    static var preferredHeight: CGFloat { 44 }
    
   
    
    enum NavigationAction {
        case back
        case share
        case save
        case addTag
        case togglePip
        case addToGroup
    }

    var onAction: ((NavigationAction) -> Void)?
    
    /// 是否支持画中画，自动控制按钮显示/隐藏
    var isPipSupported: Bool = false {
        didSet { pipButton.isHidden = !isPipSupported }
    }
        
    /// 画中画激活状态，自动切换图标
    var isPipActive: Bool = false {
        didSet { updatePipIcon() }
    }
    
    private lazy var backButton = UIButton.create(systemName: "chevron.left", fontSize: 13) { [weak self] in
        self?.onAction?(.back)
    }
        
    private lazy var pipButton = UIButton.create(systemName: "pip.enter", fontSize: 13) { [weak self] in
        self?.onAction?(.togglePip)
    }
    
    private lazy var menuButton: UIButton = {
        let btn = UIButton.create(systemName: "ellipsis.circle", fontSize: 13)
        btn.menu = buildMenu()
        btn.showsMenuAsPrimaryAction = true
        return btn
    }()
    
    private let titleLabel: UILabel = .make(
        font: .systemFont(ofSize: 16, weight: .semibold),
        color: .white,
        alignment: .center
    )
        
    private let subtitleLabel: UILabel = .make(
        font: .systemFont(ofSize: 11),
        color: .white.withAlphaComponent(0.8),
        alignment: .center
    )
    
    private lazy var titleStack: UIStackView = {
        let stack = UIStackView.make(axis: .vertical, spacing: 2, alignment: .center)
        stack.addArrangedSubviews([titleLabel, subtitleLabel])
        return stack
    }()
    
    override init(frame: CGRect) {
        super.init(frame: frame)
        setupLayout()
    }
        
    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }
    
    private func setupLayout() {
        addSubview(backButton)
        backButton.setTitle("返回", for: .normal)
        backButton.snp.makeConstraints { make in
            make.leading.height.equalToSuperview()
        }
        
        let rightStack = UIStackView(arrangedSubviews: [pipButton, menuButton])
        rightStack.axis = .horizontal
        rightStack.spacing = 0
        
        addSubview(rightStack)
        rightStack.snp.makeConstraints { make in
            make.trailing.height.equalToSuperview()
            make.centerY.equalTo(backButton)
        }
        
        pipButton.snp.makeConstraints { make in
            make.leading.equalToSuperview()
            make.size.equalTo(44)
        }
        
        menuButton.snp.makeConstraints { make in
            make.trailing.equalToSuperview()
            make.size.equalTo(44)
        }
        
        addSubview(titleStack)
        titleStack.snp.makeConstraints { make in
            make.centerX.equalToSuperview()
            make.centerY.equalTo(backButton)
            make.height.equalToSuperview()
            make.leading.greaterThanOrEqualTo(backButton.snp.trailing).offset(12)
            make.trailing.lessThanOrEqualTo(rightStack.snp.leading).offset(-12)
        }
    }
    
    func setTitle(_ title: String, subtitle: String? = nil) {
        titleLabel.text = title
        subtitleLabel.text = subtitle
        subtitleLabel.isHidden = (subtitle == nil)
    }
    
    private func updatePipIcon() {
        pipButton.configuration?.image = UIImage(systemName: isPipActive ? "pip.exit" : "pip.enter")
    }
    
    private func buildMenu() -> UIMenu {
        let actions: [(String, String, NavigationAction)] = [
            ("Share", "square.and.arrow.up", .share),
            ("Save", "doc.on.doc", .save),
            ("Add Tags", "tag", .addTag),
            ("Add to Album", "square.stack", .addToGroup),
        ]
            
        let menuItems = actions.map { item in
            UIAction(title: item.0, image: UIImage(systemName: item.1)) { [weak self] _ in
                self?.onAction?(item.2)
            }
        }
        return UIMenu(title: "", children: menuItems)
    }
}
