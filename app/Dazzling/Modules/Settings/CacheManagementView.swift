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

import SwiftUI
import UIKit

import Charts

final class CacheManagementController: BaseSwiftUIContainerViewController<CahceManagementView> {
    init(cacheManager: CacheManager) {
        super.init(rootView: CahceManagementView(manager: cacheManager))
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLoad() {
        super.viewDidLoad()

        title = "缓存管理"
        view.backgroundColor = .systemBackground
    }
}

struct CahceManagementView: View {
    @Bindable var manager: CacheManager
    @State private var isClearing = false
    @State private var selectedTypes: Set<CacheType> = [.thumbnail]

    var body: some View {
        VStack(spacing: 0) {
            VStack(spacing: 0) {
                VStack(spacing: 0) {
                    ForEach(CacheType.allCases, id: \.self) { type in
                        row(type)

                        if type != CacheType.allCases.last {
                            Divider()
                                .padding(.leading, 72)
                                .opacity(0.4)
                        }
                    }
                }

                Button { performClear() } label: {
                    ZStack {
                        // 清理中的 Loading 状态
                        if isClearing {
                            ProgressView()
                                .tint(.white)
                                .controlSize(.regular)
                        } else {
                            // 正常/计算状态
                            HStack(spacing: 4) {
                                Text("清除所选")
                                Text(selectedSizeText)
                                    .opacity(0.7)
                            }
                            .font(.system(size: 17, weight: .semibold))
                        }
                    }
                    .frame(maxWidth: .infinity)
                    .frame(height: 50)
                    .background(isButtonDisabled ? Color.gray.opacity(0.3) : Color.blue)
                    .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                    .foregroundStyle(.white)
                }
                .disabled(isButtonDisabled) // 核心：计算中或清理中均禁用
                .padding(.horizontal, 16)
                .padding(.top, 12)
                .padding(.bottom, 16)
                .animation(.spring(duration: 0.3), value: isClearing)
                .animation(.spring(duration: 0.3), value: manager.isCalculating)
            }
            .background(
                RoundedRectangle(cornerRadius: 12, style: .continuous)
                    .fill(Color(.secondarySystemGroupedBackground))
            )
            .padding(.horizontal, 16)
            .opacity(isClearing ? 0.8 : 1.0)
            .disabled(isClearing)

            Spacer()
        }
        .padding(.top, 20)
        .background(Color(uiColor: .systemGroupedBackground))
        .task {
            await manager.refreshAllStats()
        }
    }

    var isButtonDisabled: Bool {
        manager.isCalculating || isClearing || selectedTypes.isEmpty
    }

    func performClear() {
        // 触发触感反馈
        UIImpactFeedbackGenerator(style: .medium).prepare()

        withAnimation { isClearing = true }

        Task {
            UIImpactFeedbackGenerator(style: .medium).impactOccurred()
            await manager.clear(selectedTypes)

            // 清理完成后恢复状态
            withAnimation { isClearing = false }
            UINotificationFeedbackGenerator().notificationOccurred(.success)
        }
    }
}

// MARK: - Row Implementation

private extension CahceManagementView {
    func row(_ type: CacheType) -> some View {
        let selected = selectedTypes.contains(type)
        let size = manager.sizes[type] ?? 0

        return Button {
            toggle(type)
        } label: {
            HStack(spacing: 16) {
                ZStack {
                    if selected {
                        Circle()
                            .fill(color(for: type))

                        Image(systemName: "checkmark")
                            .font(.system(size: 13, weight: .bold))
                            .foregroundStyle(.white)
                    } else {
                        Circle()
                            .stroke(Color(.separator), lineWidth: 1.5)
                    }
                }
                .frame(width: 26, height: 26)

                HStack(alignment: .lastTextBaseline, spacing: 6) {
                    Text(type.description)
                        .font(.system(size: 17, weight: .regular))

                    Text(percentText(for: type))
                        .font(.system(size: 15))
                        .foregroundStyle(.secondary)
                }

                Spacer(minLength: 8)

                Text(sizeText(size))
                    .font(.system(size: 17, weight: .regular))
                    .foregroundStyle(.secondary)
                    .monospacedDigit()
            }
            .padding(.horizontal, 16)
            .frame(height: 60)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

// MARK: - Helpers

private extension CahceManagementView {
    var totalSize: Int64 {
        manager.sizes.values.reduce(0, +)
    }

    var selectedSize: Int64 {
        selectedTypes.reduce(0) { partialResult, type in
            partialResult + (manager.sizes[type] ?? 0)
        }
    }

    var selectedSizeText: String {
        sizeText(selectedSize)
    }

    func toggle(_ type: CacheType) {
        if selectedTypes.contains(type) {
            selectedTypes.remove(type)
        } else {
            selectedTypes.insert(type)
        }
    }

    func percentText(for type: CacheType) -> String {
        guard totalSize > 0 else {
            return "0%"
        }

        let size = manager.sizes[type] ?? 0

        let percent =
            Double(size) / Double(totalSize)

        if percent < 0.001 {
            return "<0.1%"
        }

        if percent >= 0.995 {
            return "99%"
        }

        return String(format: "%.1f%%", percent * 100)
    }

    func sizeText(_ size: Int64) -> String {
        // 修正：ByteCountFormatter 默认可能产生 "Zero KB"，手动拦截
        if size == 0 { return "0 KB" }
        return ByteCountFormatter.string(fromByteCount: size, countStyle: .file)
    }

    // 颜色配置
    func color(for type: CacheType) -> Color {
        switch type {
        case .thumbnail: return .orange
        case .image: return Color(red: 0.11, green: 0.63, blue: 0.95) // Telegram 经典蓝
        case .video: return Color(red: 0.64, green: 0.35, blue: 0.92) // Telegram 经典紫
        }
    }
}
