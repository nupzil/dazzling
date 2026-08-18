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

import Combine
import UIKit

protocol ExploreViewModelNavigationDelegate: AnyObject {
    func showSettings(_ viewModel: ExploreViewModel)
}

final class ExploreViewModel: ObservableObject {
    enum DisplayMode { case discovery, search }
    
    enum Loadable {
        case idle
        case empty
        case loaded
        case loading
        case error(Error)
    }
    
    weak var navigationDelegate: ExploreViewModelNavigationDelegate?
    
    @Published private(set) var searchResults: StaticMediaDataSource = .init()
    @Published private(set) var trendingItems: StaticMediaDataSource = .init()
    @Published private(set) var discoveryItems: StaticMediaDataSource = .init()
    
    @Published var keyword: String = ""
    @Published var isSearchActive: Bool = false
    
    @Published var searchState: Loadable = .idle
    @Published var trendingState: Loadable = .idle
    @Published var discoveryState: Loadable = .idle
    
    private var searchTask: Task<Void, Never>?
    private var cancellables = Set<AnyCancellable>()

    let mediaUseCase: MediaUseCase
    let mediaAnalyticsUseCase: MediaAnalyticsUseCase
    
    var displayMode: DisplayMode {
        isSearchActive ? .search : .discovery
    }
    
    init(mediaUseCase: MediaUseCase, mediaAnalyticsUseCase: MediaAnalyticsUseCase) {
        self.mediaUseCase = mediaUseCase
        self.mediaAnalyticsUseCase = mediaAnalyticsUseCase
    }
    
    @MainActor
    private func doSearch(query: String) async {
        do {
            try Task.checkCancellation()
            let result = try await mediaUseCase.listMedia(request: .init(
                isDesc: true,
                pageSize: 20,
                pageToken: "",
                sortBy: .createdAt,
                scene: .all,
                filter: .init(
                    keyword: query,
                    tagIds: [],
                    groupIds: [],
                    mediaKinds: .all,
                    createdAfter: nil,
                    createdBefore: nil,
                    occurredAfter: nil,
                    occurredBefore: nil
                )
            ))
            try Task.checkCancellation()
            if query != keyword {
                throw CancellationError()
            }
            searchResults.applyStaticList(items: result.items)
            searchState = result.items.isEmpty ? .empty : .loaded
        } catch is CancellationError {
            //
        } catch {
            searchState = .error(error)
            print("搜索失败: \(error)")
        }
    }
    
    func performSearch(text: String) {
        searchTask?.cancel()
        let query = text.trimmingCharacters(in: .whitespaces)
        if query.isEmpty {
            searchState = .idle
            searchResults.applyStaticList(items: [])
            return
        }
        
        searchState = .loading
        
        searchTask = Task {
            await self.doSearch(query: text)
        }
    }
    
    @MainActor
    func refreshAll() async {
        if !keyword.isEmpty {
            performSearch(text: keyword)
            return
        }
        async let trendingTask: () = refreshTrending()
        async let discoveryTask: () = refreshDiscovery()
        
        _ = await (trendingTask, discoveryTask)
    }
    
    @MainActor
    func refreshDiscovery() async {
        if case .loading = discoveryState { return }
        discoveryState = .loading
        
        do {
            try Task.checkCancellation()
            let items = try await mediaAnalyticsUseCase.discoverMedia(limit: 20)
            try Task.checkCancellation()
            discoveryItems.applyStaticList(items: items)
            discoveryState = discoveryItems.allIDs.isEmpty ? .empty : .loaded
            
        } catch is CancellationError {
            //
        } catch {
            discoveryState = .error(error)
            print(error.localizedDescription)
        }
    }
    
    @MainActor
    func refreshTrending() async {
        if case .loading = trendingState { return }
        trendingState = .loading
        
        do {
            try Task.checkCancellation()
            let items = try await mediaAnalyticsUseCase.trendingMedia(of: .all, limit: 10)
            try Task.checkCancellation()
            trendingItems.applyStaticList(items: items)
            trendingState = trendingItems.allIDs.isEmpty ? .empty : .loaded
           
        } catch is CancellationError {
            //
        } catch {
            trendingState = .error(error)
            print(error.localizedDescription)
        }
    }
    
    func showSettings() {
        self.navigationDelegate?.showSettings(self)
    }
}
