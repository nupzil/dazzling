//
//  Created by Nupzil on 2026/3/21.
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

struct MediaKind: OptionSet, Hashable, Equatable {
    let rawValue: Int

    var isVideo: Bool { contains(.video) }
    var isImage: Bool { contains(.image) }

    static let all: MediaKind = [.image, .video, .audio]

    static let image = MediaKind(rawValue: 1 << 0)
    static let video = MediaKind(rawValue: 1 << 1)
    static let audio = MediaKind(rawValue: 1 << 2)

    var iconName: String {
        if contains(.video) { return "video.fill" }
        if contains(.image) { return "photo" }
        return "questionmark"
    }

    var count: Int {
        return rawValue.nonzeroBitCount
    }
}
