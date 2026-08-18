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

final class LibraryHubCoordinator: Coordinator {
    var childCoordinators: [any Coordinator] = []
    
    var settingsCoodinator: SettingsCoordinator
    
    var navigationController: UINavigationController

    init(navigationController: UINavigationController) {
        self.navigationController = navigationController
        self.settingsCoodinator = SettingsCoordinator(navigationController: navigationController)
    }
    
    func start() {
        let vm = LibraryHubViewModel()
        let vc = LibraryHubController(viewModel: vm)
        
        vm.navigationDelegate = self
        self.setupBackTitle(for: vc)
        self.navigationController.pushViewController(vc, animated: false)
    }
}

extension LibraryHubCoordinator: LibraryHubViewModelNavigationDelegate {
    func viewModel(_ viewModel: LibraryHubViewModel, didSelect entry: CollectionEntry) {
        switch entry {
        case .media:
            let coordinator = MediaFilterCoordinator(scene: .general, navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        case .photos:
            let coordinator = MediaFilterCoordinator(scene: .allImages, navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        case .videos:
            let coordinator = MediaFilterCoordinator(scene: .allVideos, navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        case .favorites:
            let coordinator = FavoritesCoordinator(navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        case .duplicates:
            return
        case .recentlyDeleted:
            let coordinator = RecentlyDeletedCoordinator(navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        case .allTags:
            let coordinator = HashtagListCoordinator(navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        case .allAlbums:
            let coordinator = AlbumListCoordinator(navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        case .tag(ref: let ref):
            let coordinator = HashtagCoordinator(entity: ref, navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        case .album(ref: let ref):
            let coordinator = AlbumCoordinator(entity: ref, navigationController: self.navigationController)
            coordinator.start()
            self.childCoordinators.append(coordinator)
        }
    }
    
    func showSettings(_ viewModel: LibraryHubViewModel) {
        self.settingsCoodinator.start()
    }
}
