//
//  Created by Nupzil on 2026/3/24.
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

protocol LibrarySelectionToolbarActionDelegate: AnyObject {
    func onShare()
    func onDelete()
}

class LibrarySelectionToolbarView: UIView {
    let toolbar = UIToolbar()
    let countLabel = UILabel()
    private var shareItem: UIBarButtonItem!
    private var deleteItem: UIBarButtonItem!
    private var moreItem: UIBarButtonItem!

    weak var actionDelegate: LibrarySelectionToolbarActionDelegate?

    init() {
        super.init(frame: .zero)
        setup()
        setupToolbarItems()
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    private func setup() {
        addSubview(toolbar)
        toolbar.isTranslucent = true
        toolbar.clipsToBounds = false
        toolbar.translatesAutoresizingMaskIntoConstraints = false
        NSLayoutConstraint.activate([
            toolbar.topAnchor.constraint(equalTo: safeAreaLayoutGuide.topAnchor),
            toolbar.leadingAnchor.constraint(equalTo: leadingAnchor),
            toolbar.trailingAnchor.constraint(equalTo: trailingAnchor),
            toolbar.bottomAnchor.constraint(equalTo: bottomAnchor, constant: -44)
        ])
    }

    @objc private func shareTapped() {
        actionDelegate?.onShare()
    }

    @objc private func deleteTapped() {
        actionDelegate?.onDelete()
    }

    private func setupToolbarItems() {
        shareItem = UIBarButtonItem(
            image: UIImage(systemName: "square.and.arrow.up"),
            style: .plain,
            target: self,
            action: #selector(shareTapped)
        )

        deleteItem = UIBarButtonItem(
            image: UIImage(systemName: "trash"),
            style: .plain,
            target: self,
            action: #selector(deleteTapped)
        )

        moreItem = UIBarButtonItem(
            image: UIImage(systemName: "ellipsis.circle")
        )
        moreItem.menu = createMoreMenu()

        countLabel.text = "0 items selected"
        countLabel.font = UIFont.systemFont(ofSize: 14, weight: .semibold)
        countLabel.textColor = .label
        countLabel.textAlignment = .center
        let countItem = UIBarButtonItem(customView: countLabel)

        let space = UIBarButtonItem(barButtonSystemItem: .flexibleSpace, target: nil, action: nil)
        let fixedSpace = UIBarButtonItem(barButtonSystemItem: .fixedSpace, target: nil, action: nil)
        fixedSpace.width = 16

        // 设置到 toolbar
        toolbar.items = [shareItem, space, countItem, space, deleteItem, fixedSpace, moreItem]
    }

    func updateToolbar(selectedCount: Int) {
        // 中间文字
        if selectedCount == 0 {
            countLabel.text = "0 items selected"
        } else if selectedCount == 1 {
            countLabel.text = "1 item selected"
        } else {
            countLabel.text = "\(selectedCount) items selected"
        }

        // 按钮可用状态（没选中就禁用）
        moreItem.isEnabled = selectedCount > 0
        shareItem.isEnabled = selectedCount > 0
        deleteItem.isEnabled = selectedCount > 0
    }

    private func createMoreMenu() -> UIMenu {
        UIMenu(children: [
            UIAction(title: "Copy", image: UIImage(systemName: "doc.on.doc")) { _ in
                print("copy")
            },
            UIAction(title: "Add to Album", image: UIImage(systemName: "plus.rectangle.on.folder")) { _ in
                print("add to album")
            },
        ])
    }
}
