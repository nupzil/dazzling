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



extension MediaEntity {
    /// 核心转换逻辑
    init(from model: PBMedia) {
        self.id = model.id
        self.isFavorite = model.isFavorite
        self.description = model.description_p
        self.type = MediaKind(pb: model.type)

        self.createdAt = model.createdAt.date
        self.updatedAt = model.updatedAt.date
        self.trashedAt = model.trashedAt.date
        self.favoritedAt = model.favoriteAt.date
        
        self.tags = model.tags.map{ EntityRef(id: $0.id, name: $0.name) }
        self.groups = model.groups.map{ EntityRef(id: $0.id, name: $0.name) }
        
        if self.type.isImage {
            let img = model.image
            self.video = nil
            self.duration = 0.0
            self.image = ImageEntity(from: img)
            self.width = Int(img.width)
            self.height = Int(img.height)
            self.blurhash = img.blurHash
            self.coverURL = URL(string: img.url)!
            self.fileSize = Int64(img.fileSize)
        } else {
            let vid = model.video
            self.image = nil
            self.duration = vid.duration.timeInterval
            self.video = VideoEntity(from: vid)
            self.width = Int(vid.width)
            self.height = Int(vid.height)
            self.blurhash = vid.blurHash
            self.coverURL = URL(string: vid.coverImage)!
            self.fileSize = Int64(vid.fileSize)
        }
        
    }
}


extension ImageEntity {
    init(from model: PBImage) {
        self.id = model.id
        self.sha1 = model.sha1
        self.ext = model.extension
        self.fileName = model.fileName
        self.mimeType = model.mimeType
        self.sharpnessScore = Double(model.sharpnessScore)
        self.resolution = ResolutionLevel.from(rpc: model.resolution)
    }
}


extension VideoEntity {
    init(from model: PBVideo) {
        self.id = model.id
        self.sha1 = model.sha1
        self.url = URL(string: model.url)!
        self.ext = model.extension
        self.fileName = model.fileName
        self.mimeType = model.mimeType
        self.duration = model.duration.timeInterval
        self.bitrate = Int(model.bitrate)
        self.frameRate = Double(model.frameRate)
        self.frameCount = Int(model.frameCount)
        self.codec = model.codec
        self.format = model.format
        self.sharpnessScore = Double(model.sharpnessScore)
        self.resolution = ResolutionLevel.from(rpc: model.resolution)
    }
}
