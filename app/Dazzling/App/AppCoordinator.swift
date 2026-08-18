//
//  Created by Nupzil on 2026/2/28.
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

import SwiftUI
import UIKit

final class AppCoordinator: Coordinator {
    let tabBarController = UITabBarController()
        
    // 子协调器数组：保持引用，防止被释放
    var childCoordinators: [Coordinator] = []
        
    var navigationController: UINavigationController = .init()
    
    func start() {
        let libraryNC = UINavigationController()
        let libraryCoord = LibraryCoordinator(navigationController: libraryNC)
        libraryNC.tabBarItem = UITabBarItem(
            title: "Library",
            image: UIImage(systemName: "photo.on.rectangle.angled"),
            tag: 0
        )
                
        let collectionsNC = UINavigationController()
        let collectionsCoord = LibraryHubCoordinator(navigationController: collectionsNC)
        collectionsNC.tabBarItem = UITabBarItem(
            title: "Collections",
            image: UIImage(systemName: "rectangle.stack"),
            selectedImage: UIImage(systemName: "rectangle.stack.fill"),
        )
        collectionsNC.tabBarItem.tag = 1
                
        let analysisNC = UINavigationController()
        let analysisCoord = AnalysisCoordinator(navigationController: analysisNC)
        analysisNC.tabBarItem = UITabBarItem(
            title: "Analysis",
            image: UIImage(systemName: "sparkles"),
            tag: 2
        )

        let exploreNC = UINavigationController()
        let exploreCoord = ExploreCoordinator(navigationController: exploreNC)
        exploreNC.tabBarItem = UITabBarItem(
            title: "Explore",
            image: UIImage(systemName: "magnifyingglass"),
            tag: 3
        )

        childCoordinators = [libraryCoord, collectionsCoord, analysisCoord, exploreCoord]
                
        childCoordinators.forEach { $0.start() }
        
        tabBarController.viewControllers = [libraryNC, collectionsNC, analysisNC, exploreNC]
        
        tabBarController.selectedIndex = 2

        [libraryNC, collectionsNC, exploreNC, analysisNC].forEach { $0.applyTelegramTheme() }
        
        let appearance = UITabBarAppearance()
        appearance.configureWithDefaultBackground()
        appearance.backgroundEffect = UIBlurEffect(style: .systemThinMaterial)
        appearance.backgroundColor = UIColor.clear
        appearance.shadowColor = .clear
        appearance.shadowImage = UIImage()
        
        let activeColor = UIColor.systemBlue
        let inactiveColor = UIColor.secondaryLabel

        appearance.stackedLayoutAppearance.normal.iconColor = inactiveColor
        appearance.stackedLayoutAppearance.normal.titleTextAttributes = [
            .foregroundColor: inactiveColor,
            .font: UIFont.systemFont(ofSize: 10)
        ]

        appearance.stackedLayoutAppearance.selected.iconColor = activeColor
        appearance.stackedLayoutAppearance.selected.titleTextAttributes = [
            .foregroundColor: activeColor
        ]

        tabBarController.tabBar.standardAppearance = appearance
        tabBarController.tabBar.scrollEdgeAppearance = appearance
        
        tabBarController.tabBar.tintColor = activeColor
        tabBarController.tabBar.unselectedItemTintColor = inactiveColor
        
        navigationController.navigationBar.tintColor = .systemBlue
    }
}

extension UINavigationController {
    func applyTelegramTheme() {
        let appearance = UINavigationBarAppearance()
        appearance.configureWithDefaultBackground()
        appearance.backgroundEffect = UIBlurEffect(style: .systemThinMaterial)
        appearance.backgroundColor = UIColor.clear
        appearance.shadowColor = .clear
        appearance.shadowImage = UIImage()
        appearance.titleTextAttributes = [.foregroundColor: UIColor.label]

        navigationBar.standardAppearance = appearance
        navigationBar.scrollEdgeAppearance = appearance
        navigationBar.compactAppearance = appearance
    }
}
