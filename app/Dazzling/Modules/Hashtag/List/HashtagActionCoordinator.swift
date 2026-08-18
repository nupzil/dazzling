//
//  Created by Nupzil on 2026/4/10.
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

final class HashtagActionCoordinator: Coordinator {
    var childCoordinators: [any Coordinator] = []

    var navigationController: UINavigationController

    init(navigationController: UINavigationController) {
        self.navigationController = navigationController
    }

    func start() {
        fatalError("do not allow call")
    }

    func presentTagCreator(existingNames: Set<String>, completion: (() -> Void)? = nil) {
        let vm = HashtagEditorViewModel(entity: nil, existingNames: existingNames, hashtagUseCase: AppContainer.shared.tagUseCase)
        let vc = HashtagEditorViewController(viewModel: vm)
        vc.onSuccess = { completion?() }

        let nav = UINavigationController(rootViewController: vc)
        nav.modalPresentationStyle = .pageSheet

        if let sheet = nav.sheetPresentationController {
            sheet.detents = [.large()]

            sheet.prefersGrabberVisible = true
            sheet.preferredCornerRadius = 16
        }
        navigationController.present(nav, animated: true)
    }

    func presentTagEditor(for tag: HashtagEntity, existingNames: Set<String>, completion: (() -> Void)? = nil) {
        let vm = HashtagEditorViewModel(entity: tag, existingNames: existingNames, hashtagUseCase: AppContainer.shared.tagUseCase)
        let vc = HashtagEditorViewController(viewModel: vm)
        vc.onSuccess = { completion?() }

        let nav = UINavigationController(rootViewController: vc)
        nav.modalPresentationStyle = .pageSheet
        navigationController.present(nav, animated: true)
    }

    func presentTagMergePicker(mode: HashtagMergePickerViewModel.MergeMode, allTags: [HashtagEntity], completion: (() -> Void)? = nil) {
        let vm = HashtagMergePickerViewModel(mode: mode, allTags: allTags, hashtagUseCase: AppContainer.shared.tagUseCase)
        let vc = HashtagMergePickerViewController(viewModel: vm)

        vc.onFinish = { target in
            print("Successfully merged to \(target?.name ?? "")")
            completion?()
        }

        let nav = UINavigationController(rootViewController: vc)
        nav.modalPresentationStyle = .pageSheet
        navigationController.present(nav, animated: true)
    }
}
