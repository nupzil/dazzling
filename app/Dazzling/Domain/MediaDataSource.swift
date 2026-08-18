//
//  Created by Nupzil on 2026/3/6.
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

import Combine
import Foundation

class MediaDataSource: ObservableObject {
    /// 内部需要处理异常, 但是需要抛出来, refresh 会继续抛出去, preload 时会忽略错误
    typealias MediaLoader = (String?) async throws -> MediaCollection

    fileprivate(set) var items: [MediaID: MediaEntity] = [:]
    fileprivate(set) var indexMaps: [MediaID: Int] = [:]
    @Published fileprivate(set) var total: Int = 0
    @Published fileprivate(set) var allIDs: [MediaID] = []
    /// 用户当前浏览位置
    @Published fileprivate(set) var currentScrollingIndex: Int = 0

    fileprivate let threshold = 10
    fileprivate var loader: MediaLoader? = nil
    fileprivate var nextToken: String?
    fileprivate var hasMore: Bool = true
    fileprivate var isLoading: Bool = false
    fileprivate var currentTask: Task<Void, Never>?
    /// 内部记录上次访问地址, 只用于内部预加载的判定
    fileprivate var lastAccessedIndex: Int = -1

    init(loader: MediaLoader? = nil) {
        self.loader = loader
    }

    func setupLoader(loader: @escaping MediaLoader) {
        self.loader = loader
    }

    func current() -> MediaEntity? {
        guard currentScrollingIndex >= 0 && currentScrollingIndex < allIDs.count else { return nil }
        return items[allIDs[currentScrollingIndex]]
    }

    func item(for id: MediaID, preload: Bool) -> MediaEntity? {
        guard let index = indexMaps[id] else { return nil }
        return item(at: index, preload: preload)
    }

    func item(at index: Int, preload: Bool) -> MediaEntity? {
        guard index >= 0 && index < allIDs.count else { return nil }
        /// 在自动感知加载更多前获取数据, 避免加载数据可能的副作用
        let item = items[allIDs[index]]
        if preload, abs(index - lastAccessedIndex) > 2 {
            lastAccessedIndex = index
            preloadIfNeeded(at: index)
        }
        return item
    }

    func updateCurrentIndex(_ index: Int) {
        guard index != currentScrollingIndex else { return }
        currentScrollingIndex = index
        preloadIfNeeded(at: index)
    }

    /// 重置游标, 一般是首次进入页面使用, 或者筛选条件变化时使用
    @MainActor
    func refresh() async throws {
        if loader == nil {
            print("❌ MediaDataSource: Loader not configured!")
            return
        }
        currentTask?.cancel()
        currentTask = nil
        hasMore = true
        nextToken = nil
        isLoading = false
        items.removeAll()
        allIDs.removeAll()
        indexMaps.removeAll()
        try await fetch()
    }

    @MainActor
    func removeItem(id: MediaID) {
        guard let removeIndex = indexMaps[id] else { return }

        if removeIndex == currentScrollingIndex {
            if removeIndex == allIDs.count - 1 {
                currentScrollingIndex = max(0, removeIndex - 1)
            }
            /// 如果后面还有, 那么自动切换到下一张, index 不用改变
        }

        items.removeValue(forKey: id)
        allIDs.remove(at: removeIndex)
        total = max(0, total - 1)
        rebuildIndexMaps()
    }

    @MainActor
    func removeItems(ids: Set<MediaID>) {
        var tempTotal = total
        var tempCurrentIndex = currentScrollingIndex
        let indicesToRemove = ids.compactMap { indexMaps[$0] }.sorted(by: >)

        for removeIndex in indicesToRemove {
            let id = allIDs[removeIndex]
            if removeIndex == tempCurrentIndex {
                if removeIndex == allIDs.count - 1 {
                    tempCurrentIndex = max(0, removeIndex - 1)
                }
                // 如果后面还有，则 currentScrollingIndex 不变
            }
            tempTotal = tempTotal - 1
            items.removeValue(forKey: id)
            allIDs.remove(at: removeIndex)
        }
        rebuildIndexMaps()
        total = max(0, tempTotal)
        currentScrollingIndex = tempCurrentIndex
    }

    private func rebuildIndexMaps() {
        var newMaps: [MediaID: Int] = [:]
        for (index, id) in allIDs.enumerated() {
            newMaps[id] = index
        }
        indexMaps = newMaps
    }

    private func preloadIfNeeded(at index: Int) {
        guard hasMore, !isLoading else { return }
        if index >= allIDs.count - threshold {
            currentTask = Task {
                /// 此处的异常需要 loader 处理, 此处会忽略
                #if DEBUG
                    do {
                        try await fetch()
                    } catch {
                        print(error.grpcDescription)
                    }
                #else
                    try? await fetch()
                #endif
            }
        }
    }

    @MainActor
    private func fetch() async throws {
        guard let loader, !isLoading else { return }
        isLoading = true
        defer { isLoading = false }
        try Task.checkCancellation()
        let result = try await loader(nextToken)
        try Task.checkCancellation()
        let isRefresh = (nextToken == nil)
        total = result.total
        nextToken = result.nextToken
        hasMore = result.nextToken != nil
        updateData(with: result.items, isRefresh: isRefresh)
    }

    fileprivate func updateData(with newMedia: [MediaEntity], isRefresh: Bool) {
        var currentIDs = isRefresh ? [] : allIDs
        var currentItems = isRefresh ? [:] : items

        for media in newMedia {
            if currentItems[media.id] == nil {
                currentIDs.append(media.id)
            }
            currentItems[media.id] = media
        }

        let newIndexMaps = Dictionary(uniqueKeysWithValues: currentIDs.enumerated().map { ($0.element, $0.offset) })

        allIDs = currentIDs
        items = currentItems
        indexMaps = newIndexMaps
    }
}

final class StaticMediaDataSource: MediaDataSource {
    @Published var data: [MediaEntity] = []

    init() {
        super.init()
        self.hasMore = false
        self.nextToken = nil
    }

    override func refresh() async throws {
        fatalError("⚠️ 警告: StaticMediaDataSource 是只读预览容器，不支持 refresh")
    }

    override func removeItem(id: MediaID) {
        fatalError("⚠️ 警告: StaticMediaDataSource 不支持在预览模式下删除")
    }

    override func removeItems(ids: Set<MediaID>) {
        fatalError("⚠️ 警告: StaticMediaDataSource 不支持在预览模式下删除")
    }

    /// 核心注入方法：确保所有内部映射表的原子性更新
    func applyStaticList(items list: [MediaEntity]) {
        // 1. 更新基础数据
        let newItems = Dictionary(uniqueKeysWithValues: list.map { ($0.id, $0) })
        let newIDs = list.map { $0.id }

        // 2. 重建索引表 (用于 UIKit 转场动画精准定位)
        var newMaps: [MediaID: Int] = [:]
        for (index, id) in newIDs.enumerated() {
            newMaps[id] = index
        }

        // 3. 一次性赋值给基类属性
        data = list
        items = newItems
        allIDs = newIDs
        indexMaps = newMaps
        total = list.count

        // 4. 状态锁定
        hasMore = false
        nextToken = nil

        // 5. 修正当前索引（防止删除导致越界）
        if currentScrollingIndex >= newIDs.count {
            currentScrollingIndex = max(0, newIDs.count - 1)
        }
    }
}
