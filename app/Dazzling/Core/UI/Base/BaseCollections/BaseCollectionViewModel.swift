//
//  Created by Nupzil on 2026/4/3.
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

protocol BaseCollectionNavigationDelegate: AnyObject {
    func requestDetailNavigation(for entity: MediaEntity, dataSource: MediaDataSource)
}

class BaseCollectionViewModel: MediaGalleryViewModelType {
    let dataSource: MediaDataSource

    var cancellables = Set<AnyCancellable>()

    weak var navigationDelegate: BaseCollectionNavigationDelegate?

    let pageSize = 30

    let stateSubject: CurrentValueSubject<MediaGalleryState, Never> = .init(.init())

    var statePublisher: AnyPublisher<MediaGalleryState, Never> {
        stateSubject.eraseToAnyPublisher()
    }

    var currentState: MediaGalleryState {
        stateSubject.value
    }

    init(title: String = "", dataSource: MediaDataSource) {
        self.dataSource = dataSource
        updateState { $0.title = title }
        setupBaseBindings()
    }

    func updateState(_ transform: (inout MediaGalleryState) -> Void) {
        var newState = stateSubject.value
        transform(&newState)
        stateSubject.send(newState)
    }

    func send(_ intent: MediaGalleryIntent) {
        switch intent {
        case .updateKeyword(let keyword):
            updateState { $0.filter.keyword = keyword }
        case .toggleEdit:
            updateState {
                $0.isEditing.toggle()
                $0.selectedIDs.removeAll()
            }
        case .didTapItem(let item):
            guard currentState.isEditing else { return }
            updateState {
                if $0.selectedIDs.contains(item) {
                    $0.selectedIDs.remove(item)
                } else {
                    $0.selectedIDs.insert(item)
                }
            }
        }
    }

    func didTapItem(_ mediaId: MediaID) {
        if currentState.isEditing {
            updateState {
                if $0.selectedIDs.contains(mediaId) {
                    $0.selectedIDs.remove(mediaId)
                } else {
                    $0.selectedIDs.insert(mediaId)
                }
            }
        } else {
            guard let index = dataSource.indexMaps[mediaId], let entity = dataSource.items[mediaId] else { return }
            dataSource.updateCurrentIndex(index)
            navigationDelegate?.requestDetailNavigation(for: entity, dataSource: dataSource)
        }
    }

    func updateKindsFilter(_ kind: MediaKind) {
        var newKinds = currentState.filter.kinds

        if newKinds.contains(kind) {
            guard newKinds.count > 1 else {
                let generator = UINotificationFeedbackGenerator()
                generator.notificationOccurred(.warning)
                return
            }
            newKinds.remove(kind)
        } else {
            newKinds.insert(kind)
        }

        updateState { $0.filter.kinds = newKinds }
    }

    /// 子类需要覆盖它
    func buildMediaFilter() -> MediaRequestConfig.MediaFilter {
        return .empty
    }

    func refresh() {
        Task { [weak self] in
            try? await self?.dataSource.refresh()
        }
    }
}

extension BaseCollectionViewModel: MediaEntityProvider {
    func isSelected(_ id: MediaID) -> Bool {
        return currentState.selectedIDs.contains(id)
    }

    func entity(for id: MediaID) -> MediaEntity? {
        return dataSource.item(for: id, preload: true)
    }
}

extension BaseCollectionViewModel {
    private func setupBaseBindings() {
        stateSubject
            .map(\.filter)
            .removeDuplicates()
            .debounce(for: .milliseconds(300), scheduler: DispatchQueue.main)
            .dropFirst()
            .sink { [weak self] _ in self?.refresh() }
            .store(in: &cancellables)

        dataSource.$total
            .receive(on: DispatchQueue.main)
            .sink { [weak self] total in
                let txt = NumberFormatter.localizedString(from: NSNumber(value: total), number: .decimal)
                self?.updateState {
                    $0.total = total
                    $0.subtitle = "\(txt) items"
                }
            }
            .store(in: &cancellables)

        dataSource.$allIDs
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] items in
                self?.updateState { $0.sections = [.init(items: items, category: .main)] }
            }
            .store(in: &cancellables)

        dataSource.$currentScrollingIndex
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] index in
                self?.updateState { $0.activeItemIndex = index }
            }
            .store(in: &cancellables)
    }
}

struct MediaGalleryState: Equatable {
    struct Section: Equatable {
        var items: [Int64]
        let category: MediaSection
    }

    struct Filter: Equatable {
        var keyword: String = ""
        var kinds: MediaKind = .all
    }

    var title: String = ""
    var subtitle: String = ""

    var total: Int = 0
    var isEditing: Bool = false
    var isLoading: Bool = false
    var activeItemIndex: Int = 0
    var selectedIDs: Set<MediaID> = []

    var filter: Filter = .init()
    var sections: [Section] = []
}

enum MediaGalleryIntent {
    case updateKeyword(String)
    case toggleEdit
    case didTapItem(MediaID)
}

protocol MediaGalleryViewModelType {
    var currentState: MediaGalleryState { get }
    var statePublisher: AnyPublisher<MediaGalleryState, Never> { get }
    func send(_ intent: MediaGalleryIntent)
}
