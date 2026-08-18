//
//  Created by Nupzil on 2026/3/25.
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

enum LibrarySnapshotBuilder {
    typealias DataSourceSnapshot = NSDiffableDataSourceSnapshot<MediaTimeBucket, MediaID>

    static func build(sections: [MediaTimeBucket], allIds: [MediaID], items: [MediaID: MediaEntity]) -> DataSourceSnapshot {
        var snapshot = NSDiffableDataSourceSnapshot<MediaTimeBucket, MediaID>()

        snapshot.appendSections(sections)

        var bucketIndex = 0
        for id in allIds {
            guard let media = items[id] else { continue }
            let ts = media.createdAt.millisecondsSince1970

            while bucketIndex < sections.count {
                let bucket = sections[bucketIndex]

                if ts > bucket.endTimestamp {
                    // item 比 bucket 新 → 不可能在这个 bucket
                    bucketIndex += 1
                } else if ts < bucket.startTimestamp {
                    // item 比 bucket 老 → 应该在后面的 bucket
                    break
                } else {
                    // 命中
                    snapshot.appendItems([id], toSection: bucket)
                    break
                }
            }
        }

        return snapshot
    }
}
