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

// MARK: - Controller

final class ServerConfigController: BaseSwiftUIContainerViewController<ServerConfigView> {
    private let draft: ServerConfigDraft

    init() {
        let current = AppPreferencesManager.shared.current

        self.draft = ServerConfigDraft(
            host: current.grpcHost,
            portText: "\(current.grpcPort)"
        )

        super.init(
            rootView: ServerConfigView(draft: draft)
        )
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func viewDidLoad() {
        super.viewDidLoad()

        title = "服务器配置"

        view.backgroundColor = .systemBackground

        navigationItem.rightBarButtonItem = UIBarButtonItem(
            title: "保存",
            style: .done,
            target: self,
            action: #selector(onSave)
        )
    }

    override func viewWillAppear(_ animated: Bool) {
        super.viewWillAppear(animated)

        navigationController?.interactivePopGestureRecognizer?.delegate = self
    }

    @objc
    private func onSave() {
        view.endEditing(true)

        guard draft.isFormatValid else {
//            presentAlert(
//                title: "配置无效",
//                message: "请输入有效的主机地址与端口号"
//            )

            return
        }

        switch draft.connectionStatus {
        case .idle:

            confirmSave(
                message: "尚未进行连接测试，是否仍然保存？"
            )

        case .failure:

            confirmSave(
                message: "连接测试失败，是否仍然保存？"
            )

        case .testing:
            return

        case .success:

            applyAndDismiss()
        }
    }

    private func confirmSave(message: String) {
        let alert = UIAlertController(
            title: "确认保存",
            message: message,
            preferredStyle: .alert
        )

        alert.addAction(
            UIAlertAction(
                title: "取消",
                style: .cancel
            )
        )

        alert.addAction(
            UIAlertAction(
                title: "仍然保存",
                style: .default
            ) { [weak self] _ in

                self?.applyAndDismiss()
            }
        )

        present(alert, animated: true)
    }

    private func applyAndDismiss() {
        guard let port = Int(draft.portText) else {
            return
        }

        let manager = AppPreferencesManager.shared

        manager.current.grpcHost = draft.host
        manager.current.grpcPort = port

        reconnectGRPC()

        navigationController?.popViewController(animated: true)
    }

    private func reconnectGRPC() {
        /*
         推荐：

         1. 创建新 channel
         2. health check
         3. replace active client
         4. shutdown old client

         不要直接 destroy old client
         */

        print("Reconnect gRPC")
    }

    private func presentDiscardAlert() {
        let alert = UIAlertController(
            title: "放弃修改？",
            message: "未保存的服务器配置将会丢失。",
            preferredStyle: .alert
        )

        alert.addAction(
            UIAlertAction(
                title: "继续编辑",
                style: .cancel
            )
        )

        alert.addAction(
            UIAlertAction(
                title: "放弃修改",
                style: .destructive
            ) { [weak self] _ in

                self?.navigationController?.popViewController(
                    animated: true
                )
            }
        )

        present(alert, animated: true)
    }
}

// MARK: - UIGestureRecognizerDelegate

extension ServerConfigController: UIGestureRecognizerDelegate {
    func gestureRecognizerShouldBegin(
        _ gestureRecognizer: UIGestureRecognizer
    ) -> Bool {
        if draft.hasChanges {
            presentDiscardAlert()

            return false
        }

        return true
    }
}

// MARK: - Draft

@Observable
final class ServerConfigDraft {
    enum ConnectionStatus {
        case idle
        case testing
        case success
        case failure
    }

    let originalHost: String
    let originalPort: String

    var host: String
    var portText: String

    var connectionStatus: ConnectionStatus = .idle

    init(
        host: String,
        portText: String
    ) {
        self.originalHost = host
        self.originalPort = portText

        self.host = host
        self.portText = portText
    }

    var parsedPort: Int? {
        Int(portText)
    }

    var isFormatValid: Bool {
        let trimmed = host.trimmingCharacters(
            in: .whitespacesAndNewlines
        )

        guard !trimmed.isEmpty else {
            return false
        }

        guard let parsedPort else {
            return false
        }

        return (1 ... 65535).contains(parsedPort)
    }

    var hasChanges: Bool {
        host != originalHost ||
            portText != originalPort
    }
}

// MARK: - View

struct ServerConfigView: View {
    @Bindable var draft: ServerConfigDraft

    @FocusState private var focusedField: Field?

    @State private var failureMessage = ""

    enum Field {
        case host
        case port
    }

    var body: some View {
        List {
            serverSection

            statusSection

            actionSection
        }
        .listStyle(.insetGrouped)
        .navigationBarTitleDisplayMode(.inline)
        .scrollDismissesKeyboard(.interactively)
    }
}

// MARK: - Sections

private extension ServerConfigView {
    var serverSection: some View {
        Section {
            SettingsInputRow(
                title: "主机地址",
                systemImage: "network"
            ) {
                TextField(
                    "192.168.1.100",
                    text: $draft.host
                )
                .focused($focusedField, equals: .host)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .multilineTextAlignment(.trailing)
                .submitLabel(.next)
                .onSubmit {
                    focusedField = .port
                }
            }

            SettingsInputRow(
                title: "端口",
                systemImage: "number"
            ) {
                TextField(
                    "50051",
                    text: $draft.portText
                )
                .focused($focusedField, equals: .port)
                .keyboardType(.numberPad)
                .multilineTextAlignment(.trailing)
            }

        } header: {
            Text("连接信息")
        } footer: {
            VStack(alignment: .leading, spacing: 8) {
                if !draft.isFormatValid {
                    Text("请输入有效的主机地址与端口号")
                        .foregroundColor(.red)
                }

                Text("局域网环境建议使用 IP 地址而不是 localhost。")
                
                Text("应用所有数据通信均基于 gRPC 协议。")

                Link(destination: URL(string: "https://github.com/ssss")!) {
                    Label("查看服务协议与接口文档", systemImage: "link")
                }
                .font(.footnote)
            }
        }
    }

    var statusSection: some View {
        Section {
            HStack(spacing: 12) {
                Image(systemName: statusIcon)
                    .foregroundColor(statusColor)

                VStack(alignment: .leading, spacing: 2) {
                    Text("连接状态")
                        .font(.subheadline)

                    Text(statusText)
                        .font(.caption)
                        .foregroundColor(statusColor)
                }

                Spacer()

                if draft.connectionStatus == .testing {
                    ProgressView()
                        .controlSize(.small)
                }
            }

        } header: {
            Text("状态")
        }
    }

    var actionSection: some View {
        Section {
            Button {
                focusedField = .host

                testConnection()

            } label: {
                HStack {
                    Spacer()

                    if draft.connectionStatus == .testing {
                        ProgressView()
                            .controlSize(.small)

                        Text("正在测试...")

                    } else {
                        Label(
                            "测试连接",
                            systemImage: "bolt.horizontal.circle"
                        )
                    }

                    Spacer()
                }
            }
            .disabled(
                !draft.isFormatValid ||
                    draft.connectionStatus == .testing
            )
        }
    }
}

// MARK: - Test

private extension ServerConfigView {
    func testConnection() {
        guard draft.isFormatValid else {
            return
        }

        draft.connectionStatus = .testing

        Task {
            try? await Task.sleep(
                nanoseconds: 1_500_000_000
            )

            await MainActor.run {
                let host = draft.host.lowercased()

                if host.contains("192.168")
                    || host.contains("127.0.0.1")
                    || host.contains("10.")
                    || host.contains("localhost")
                {
                    draft.connectionStatus = .success

                } else {
                    failureMessage = "无法连接到服务器"

                    draft.connectionStatus = .failure
                }
            }
        }
    }

    var statusText: String {
        switch draft.connectionStatus {
        case .idle:
            return "未测试"

        case .testing:
            return "正在测试连接..."

        case .success:
            return "连接成功"

        case .failure:
            return failureMessage
        }
    }

    var statusColor: Color {
        switch draft.connectionStatus {
        case .idle:
            return .secondary

        case .testing:
            return .orange

        case .success:
            return .green

        case .failure:
            return .red
        }
    }

    var statusIcon: String {
        switch draft.connectionStatus {
        case .idle:
            return "circle.dashed"

        case .testing:
            return "dot.radiowaves.left.and.right"

        case .success:
            return "checkmark.circle.fill"

        case .failure:
            return "xmark.octagon.fill"
        }
    }
}

// MARK: - Row

struct SettingsInputRow<Content: View>: View {
    let title: String
    let systemImage: String

    @ViewBuilder var content: Content

    var body: some View {
        HStack(spacing: 12) {
            ZStack {
                RoundedRectangle(cornerRadius: 8)
                    .fill(Color.blue.opacity(0.12))
                    .frame(width: 30, height: 30)

                Image(systemName: systemImage)
                    .font(
                        .system(
                            size: 14,
                            weight: .semibold
                        )
                    )
                    .foregroundColor(.blue)
            }

            Text(title)

            Spacer(minLength: 12)

            content
                .foregroundColor(.secondary)
        }
        .padding(.vertical, 2)
    }
}
