//
//  Created by Nupzil on 2025/8/21.
//
//  Copyright © 2025 Nupzil <vvgvjks@gmail.com>.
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

struct RootCoordinatorView: UIViewControllerRepresentable {
    let appCoordinator = AppCoordinator()
    func makeUIViewController(context: Context) -> UITabBarController {
        appCoordinator.start()

        return appCoordinator.tabBarController
    }

    func updateUIViewController(_ uiViewController: UITabBarController, context: Context) {
        // 这里处理来自 SwiftUI 的状态更新（如果需要）
    }
}

/**
 do {
     let session = AVAudioSession.sharedInstance()
     try session.setCategory(.playback, mode: .moviePlayback)
     try session.setActive(true)
 } catch {
     print("Failed to set audio session category.")
 }

 */

@main
struct DazzlingApp: App {
    @Environment(\.scenePhase) private var scenePhase

    init() {
        #if DEBUG
            Bundle(path: "/Applications/InjectionIII.app/Contents/Resources/iOSInjection.bundle")?.load()
        #endif
    }

    var body: some Scene {
        WindowGroup {
            RootCoordinatorView()
                .ignoresSafeArea() // 让 UIKit 接管全屏，包括状态栏
        }
        .onChange(of: scenePhase) {
//            通常情况下：在移动 App 中，你甚至可以不手动调用 shutdown。系统杀死进程时会自动清理。
            if scenePhase == .background {
//                await GRPCClientManager.shared.shutdown()
                // 如果你希望在进入后台时彻底断开连接（慎用，重连有开销）
            }
        }
    }
}

#Preview {
    RootCoordinatorView()
        .ignoresSafeArea()
}
