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

final class MediaFilterController: BaseCollectionController {
    enum Scene {
        case general
        case allVideos
        case allImages

        var title: String {
            switch self {
            case .general:
                return "全部媒体"
            case .allVideos:
                return "全部视频"
            case .allImages:
                return "全部图片"
            }
        }
    }

    private var scene: Scene = .general

    init(scene: Scene, viewModel: MediaFilterViewModel) {
        self.scene = scene
        let layoutFactory = StandardGridLayoutFactory()
        super.init(dataProvider: viewModel, viewModel: viewModel, layoutFactory: layoutFactory)
    }

    override var showsMediaKindFilters: Bool {
        switch scene {
        case .general:
            return true
        case .allVideos:
            return false
        case .allImages:
            return false
        }
    }
}
