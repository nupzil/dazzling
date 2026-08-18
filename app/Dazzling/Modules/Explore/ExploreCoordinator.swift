//
//  Created by Nupzil on 2026/3/5.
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

final class ExploreCoordinator: Coordinator {
    var childCoordinators: [any Coordinator] = []
    
    var settingsCoodinator: SettingsCoordinator
    
    var navigationController: UINavigationController

    init(navigationController: UINavigationController) {
        self.navigationController = navigationController
        self.settingsCoodinator = SettingsCoordinator(navigationController: navigationController)
    }
    
    func start() {
        let vm = ExploreViewModel(
            mediaUseCase: AppContainer.shared.mediaUseCase,
            mediaAnalyticsUseCase: AppContainer.shared.mediaAnalyticsUseCase
        )
        vm.navigationDelegate = self
        let vc = ExploreController(viewModel: vm)
        
        navigationController.pushViewController(vc, animated: false)
    }
}

extension ExploreCoordinator: ExploreViewModelNavigationDelegate {
    func showSettings(_ viewModel: ExploreViewModel) {
        self.settingsCoodinator.start()
    }
}
