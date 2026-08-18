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

import ProtoAPI
import Foundation

extension HashtagEntity {
    init(from model: PBTag) {
        self.id = model.id
        self.name = model.name
        self.createdAt = model.createdAt.date
        self.mediaCount = Int(model.mediaCount)
    }
}

extension GroupEntity {
    init(from model: PBGroup) {
        self.id = model.id
        self.name = model.name
        self.description = model.description_p
        self.mediaCount = Int(model.mediaCount)

        self.coverId = model.coverID == 0 ? nil : model.coverID
        self.coverURL = model.coverURL.isEmpty ? nil : URL(string: model.coverURL)

        self.createdAt = model.createdAt.date
        self.updatedAt = model.updatedAt.date
    }
}
