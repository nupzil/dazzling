//
//  Created by Nupzil on 2026/4/4.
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

class MediaFilterCoordinator: BaseCollectionCoordinator {
    private let scene: MediaFilterController.Scene

    init(scene: MediaFilterController.Scene, navigationController: UINavigationController) {
        self.scene = scene
        super.init(navigationController: navigationController)
    }

    override func start() {
        let kinds: MediaKind = self.scene == .allImages ? .image : self.scene == .allVideos ? .video : .all
        let vm = MediaFilterViewModel(
            title: self.scene.title,
            kinds: kinds,
            mediaUseCase: AppContainer.shared.mediaUseCase
        )
        let vc = MediaFilterController(scene: scene, viewModel: vm)
        self.setupBackTitle(for: vc)
        vm.navigationDelegate = self
        vc.hidesBottomBarWhenPushed = true
        self.navigationController.pushViewController(vc, animated: true)
    }
}
