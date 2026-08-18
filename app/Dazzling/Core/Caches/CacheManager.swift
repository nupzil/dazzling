//
//  Created by Nupzil on 2026/5/7.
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

import Foundation
import Kingfisher

enum CacheType: CaseIterable {
    case image // Kingfisher 管理的图片
    case video // 自研管理的完整视频
    case thumbnail // 视频封面

    var description: String {
        switch self {
        case .image: return "图片缓存"
        case .video: return "视频文件"
        case .thumbnail: return "视频封面"
        }
    }

    var priority: Int {
        switch self {
        case .thumbnail: return 0 // 最不重要，优先删
        case .image: return 1
        case .video: return 2 // 最重要
        }
    }
}

struct CacheEntry {
    let id: String
    let size: Int64
    let lastAccessDate: Date
    let type: CacheType
    let fileURL: URL
}

final class UnifiedDiskCacheManager {
    // 注册的子缓存实例
    private var instances: [GenericDiskInstance] = []

    // 总配额（由用户在 UI 设置）
    var totalQuota: Int64 = 20 * 1024 * 1024 * 1024

    func register(_ instance: GenericDiskInstance) {
        instances.append(instance)
    }

    func requestSpace(needed: Int64) {
        // 直接一次性获取所有条目，减少磁盘遍历次数
        let allEntries = instances.flatMap { $0.getAllEntries() }
        let currentTotal = allEntries.reduce(0) { $0 + $1.size }

        guard currentTotal + needed > totalQuota else { return }

        // 排序：优先级从低到高（thumbnail=0 最先删），时间从旧到新
        let sortedEntries = allEntries.sorted { a, b in
            if a.type.priority != b.type.priority {
                return a.type.priority < b.type.priority
            }
            return a.lastAccessDate < b.lastAccessDate
        }

        var spaceToFree = (currentTotal + needed) - totalQuota
        for entry in sortedEntries {
            guard spaceToFree > 0 else { break }

            if let instance = instances.first(where: { $0.type == entry.type }) {
                instance.remove(id: entry.id)
                spaceToFree -= entry.size
                print("UnifiedCache: Evicted \(entry.type) - \(entry.id) to free \(entry.size) bytes")
            }
        }
    }
}

final class GenericDiskInstance {
    let type: CacheType
    let directory: URL
    private let fm = FileManager.default

    init(type: CacheType, name: String) {
        self.type = type
        let root = fm.urls(for: .cachesDirectory, in: .userDomainMask)[0]
        self.directory = root.appendingPathComponent("com.dazzling.\(name)")
        try? fm.createDirectory(at: directory, withIntermediateDirectories: true)
    }

    func fileURL(id: String) -> URL {
        directory.appendingPathComponent(id)
    }

    func updateAccessDate(id: String) {
        var url = fileURL(id: id)
        guard fm.fileExists(atPath: url.path) else { return }
        var resourceValues = URLResourceValues()
        resourceValues.contentAccessDate = Date()
        try? url.setResourceValues(resourceValues)
    }

    func getAllEntries() -> [CacheEntry] {
        let keys: [URLResourceKey] = [.fileSizeKey, .contentAccessDateKey]
        guard let files = try? fm.contentsOfDirectory(at: directory, includingPropertiesForKeys: keys) else { return [] }

        return files.map { url in
            let res = try? url.resourceValues(forKeys: Set(keys))
            return CacheEntry(
                id: url.lastPathComponent,
                size: Int64(res?.fileSize ?? 0),
                lastAccessDate: res?.contentAccessDate ?? .distantPast,
                type: self.type,
                fileURL: url
            )
        }
    }

    func remove(id: String) {
        try? fm.removeItem(at: fileURL(id: id))
    }

    func removeAll() {
        let files = (try? fm.contentsOfDirectory(at: directory, includingPropertiesForKeys: nil)) ?? []
        for file in files {
            try? fm.removeItem(at: file)
        }
    }

    func save(id: String, data: Data) {
        try? data.write(to: fileURL(id: id))
    }
}

@Observable
final class CacheManager {
    static let shared = CacheManager()

    private let imageCache: GenericDiskInstance
    private let videoStorage: GenericDiskInstance
    private let thumbnailCache: GenericDiskInstance
    private let unifiedDiskCacheManager = UnifiedDiskCacheManager()

    // MARK: UI State

    var sizes: [CacheType: Int64] = [:]
    var isCalculating = false
    
    var quota: Int64 = 20 * 1024 * 1024 * 1024 {
        didSet {
            unifiedDiskCacheManager.totalQuota = quota
        }
    }

    private init() {
        self.imageCache = GenericDiskInstance(type: .image, name: "images")
        self.videoStorage = GenericDiskInstance(type: .video, name: "videos")
        self.thumbnailCache = GenericDiskInstance(type: .thumbnail, name: "thumbnails")

        unifiedDiskCacheManager.register(imageCache)
        unifiedDiskCacheManager.register(videoStorage)
        unifiedDiskCacheManager.register(thumbnailCache)
    }

    func getData(id: String, type: CacheType) -> Data? {
        let instance = getInstance(for: type)
        let url = instance.fileURL(id: id)

        guard FileManager.default.fileExists(atPath: url.path) else { return nil }

        // 异步更新访问时间，不阻塞读取
        Task(priority: .background) {
            instance.updateAccessDate(id: id)
        }

        return try? Data(contentsOf: url)
    }

    func getCachedVideoURL(id: String) -> URL? {
        let url = videoStorage.fileURL(id: id)
        guard FileManager.default.fileExists(atPath: url.path) else { return nil }

        videoStorage.updateAccessDate(id: id)
        return url
    }

    func saveData(id: String, type: CacheType, data: Data) async {
        let size = Int64(data.count)

        // 1. 请求空间（如果超限，这里会执行驱逐）
        unifiedDiskCacheManager.requestSpace(needed: size)

        // 2. 写入文件
        let instance = getInstance(for: type)
        instance.save(id: id, data: data)

        // 3. 更新统计状态
        await refreshAllStats()
    }

    @MainActor
    func refreshAllStats() async {
        isCalculating = true
        // 开启 TaskGroup 并行计算三个目录的大小
        await withTaskGroup(of: (CacheType, Int64).self) { group in
            for type in CacheType.allCases {
                group.addTask {
                    let instance = self.getInstance(for: type)
                    let size = instance.getAllEntries().reduce(0) { $0 + $1.size }
                    return (type, size)
                }
            }
            for await (type, size) in group {
                self.sizes[type] = size
            }
        }
        isCalculating = false
    }

    func clear(_ types: Set<CacheType>) async {
        for type in types {
            getInstance(for: type).removeAll()
        }
        await refreshAllStats()
    }

    private func getInstance(for type: CacheType) -> GenericDiskInstance {
        switch type {
        case .image: return imageCache
        case .video: return videoStorage
        case .thumbnail: return thumbnailCache
        }
    }
}
