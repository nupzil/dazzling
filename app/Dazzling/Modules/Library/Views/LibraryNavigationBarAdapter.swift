//
//  Created by Nupzil on 2026/3/25.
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

protocol LibraryNavigationBarAdapterDelegate: AnyObject {
    func navAdapterDidTapSelect(_ adapter: LibraryNavigationBarAdapter)
    func navAdapter(_ adapter: LibraryNavigationBarAdapter, searchTextChanged text: String)
}

class LibraryNavigationBarAdapter: NSObject {
    private weak var navigationItem: UINavigationItem?
    private weak var delegate: LibraryNavigationBarAdapterDelegate?

    private let titleLabel = UILabel()
    private let subtitleLabel = UILabel()
    private let searchController = UISearchController(searchResultsController: nil)

    init(navigationItem: UINavigationItem, delegate: LibraryNavigationBarAdapterDelegate) {
        self.navigationItem = navigationItem
        self.delegate = delegate
        super.init()
        setupSearchController()
        setupAppearance()
        updateRightButtons(type: .select, enabled: true)
    }

    private func setupAppearance() {
        navigationItem?.titleView = setupTitleView()
        navigationItem?.hidesSearchBarWhenScrolling = true
    }

    private func setupTitleView() -> UIView {
        let stack = UIStackView(arrangedSubviews: [
            titleLabel,
            subtitleLabel,
        ])

        stack.axis = .vertical
        stack.alignment = .center
        stack.spacing = 0

        titleLabel.text = "Library"
        titleLabel.font = .systemFont(ofSize: 17, weight: .semibold)

        subtitleLabel.font = .systemFont(ofSize: 12)
        subtitleLabel.textColor = .secondaryLabel

        let titleView = UIView()
        titleView.addSubview(stack)

        stack.translatesAutoresizingMaskIntoConstraints = false
        NSLayoutConstraint.activate([
            stack.centerXAnchor.constraint(equalTo: titleView.centerXAnchor),
            stack.centerYAnchor.constraint(equalTo: titleView.centerYAnchor),
        ])
        return titleView
    }

    private func setupSearchController() {
        searchController.searchResultsUpdater = self
        searchController.obscuresBackgroundDuringPresentation = false
        searchController.searchBar.placeholder = "Search..."
        navigationItem?.searchController = searchController
    }

    func update(state: LibraryNavigationStateModel) {
        titleLabel.text = state.title
        subtitleLabel.text = state.subtitle
        updateRightButtons(type: state.rightBarButtonType, enabled: true)
    }

    private func updateRightButtons(type: LibraryNavigationStateModel.RightButtonType, enabled: Bool) {
        let action = UIAction { [weak self] _ in
            guard let self = self else { return }
            self.delegate?.navAdapterDidTapSelect(self)
        }

        let item: UIBarButtonItem?
        switch type {
        case .select: item = UIBarButtonItem(title: "Select", primaryAction: action)
        case .cancel: item = UIBarButtonItem(title: "Cancel", primaryAction: action)
        case .hidden: item = nil
        }
        
        item?.isEnabled = enabled
        navigationItem?.rightBarButtonItem = item
    }
}

extension LibraryNavigationBarAdapter: UISearchResultsUpdating {
    func updateSearchResults(for searchController: UISearchController) {
        let text = searchController.searchBar.text ?? ""
        delegate?.navAdapter(self, searchTextChanged: text)
    }
}
