//
//  Created by Nupzil on 2026/4/8.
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

final class HashtagListCoordinator: Coordinator {
    var childCoordinators: [any Coordinator] = []
    var navigationController: UINavigationController

    private let actionCoordinator: HashtagActionCoordinator

    init(navigationController: UINavigationController) {
        self.navigationController = navigationController
        self.actionCoordinator = .init(navigationController: navigationController)
    }

    func start() {
        let vm = HashtagListViewModel(tagUseCase: AppContainer.shared.tagUseCase)
        vm.navigationDelegate = self

        let vc = HashtagListController(viewModel: vm)
        setupBackTitle(for: vc)
        vc.hidesBottomBarWhenPushed = true
        self.smoothPush(vc, animated: true)
    }
}

extension HashtagListCoordinator: HashTagListViewModelNavigationDelegate {
    func hashtagListViewModel(_ viewModel: HashtagListViewModel, navigateToMediaWith hashtag: HashtagEntity) {
        let entity = EntityRef(id: hashtag.id, name: hashtag.name)
        let coordinator = HashtagCoordinator(entity: entity, navigationController: navigationController)
        coordinator.start()
        self.childCoordinators.append(coordinator)
    }

    func hashtagListViewModel(_ viewModel: HashtagListViewModel, requestCreateWith existingNames: Set<String>) {
        self.actionCoordinator.presentTagCreator(existingNames: existingNames) {
            viewModel.markAsDirty()
        }
    }

    func hashtagListViewModel(_ viewModel: HashtagListViewModel, requestEdit tag: HashtagEntity, existingNames: Set<String>) {
        self.actionCoordinator.presentTagEditor(for: tag, existingNames: existingNames) {
            viewModel.markAsDirty()
        }
    }

    func hashtagListViewModel(_ viewModel: HashtagListViewModel, requestMerge sources: [HashtagEntity], allTags: [HashtagEntity]) {
        self.actionCoordinator.presentTagMergePicker(mode: .merge(sources: sources), allTags: allTags) {
            viewModel.markAsDirty()
        }
    }

    func hashtagListViewModel(_ viewModel: HashtagListViewModel, requestMergeInto selected: [HashtagEntity], allTags: [HashtagEntity]) {
        self.actionCoordinator.presentTagMergePicker(mode: .mergeInto(selected: selected), allTags: allTags) {
            viewModel.markAsDirty()
        }
    }
}
