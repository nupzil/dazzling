//
//  Created by Nupzil on 2026/4/9.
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

struct ProfileView: View {
    var viewModel: SettingsViewModel

    var body: some View {
        @Bindable var prefs = viewModel.manager
        
        List {
            Section {
                Picker(selection: $prefs.current.appearanceMode, label: Label("显示模式", systemImage: "paintbrush")) {
                        ForEach(AppearanceMode.allCases, id: \.self) { mode in
                            Text(mode.rawValue).tag(mode)
                        }
                    }
            } header: {
                Text("外观")
            }

            Section {
                Toggle(isOn: $prefs.current.autoPlayVideo) {
                    Label("自动播放视频", systemImage: "play.circle.fill")
                }

                Toggle(isOn: $prefs.current.loopVideo) {
                    Label("循环播放视频", systemImage: "repeat")
                }

            } header: {
                Text("播放")
            }
            
            
            #if DEBUG
            Section {
                Button { viewModel.onNavigate(.server) } label: {
                    SettingsRow(
                        title: "服务器配置",
                        icon: "server.rack",
                        value: "\(prefs.current.grpcHost)"
                    )
                }
            } header: {
                Text("网络")
            }
            #endif

            Section {
                Button { viewModel.onNavigate(.storage) } label: {
                    SettingsRow(
                        title: "存储与缓存",
                        icon: "internaldrive"
                    )
                }

            } header: {
                Text("数据")

            } footer: {
                Text("管理缓存与本地存储")
            }

            Section {} footer: {
                VStack(alignment: .center, spacing: 12) {
                    VStack(alignment: .center, spacing: 2) {
                        Text("\(Bundle.main.displayName) for iOS")
                            .font(.footnote.weight(.medium))
                        Text("Version \(Bundle.main.appVersion) (Build \(Bundle.main.appBuild))")
                            .font(.caption2)
                            .foregroundColor(.secondary)
                    }
                    Button {
                        if let url = URL(string: AppPreferencesManager.Constants.github) {
                            UIApplication.shared.open(url)
                        }
                    } label: {
                        Text("\(AppPreferencesManager.Constants.github)")
                            .font(.caption2)
                    }
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 20)
            }
        }
        .listStyle(.insetGrouped)
    }
}

private struct SettingsRow: View {
    let title: String
    let icon: String
    var value: String? = nil

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: icon)
                .font(.system(size: 14, weight: .semibold))
                .foregroundColor(.blue)

            Text(title)
                .foregroundColor(.primary)

            Spacer()

            if let value {
                Text(value)
                    .font(.subheadline)
                    .foregroundColor(.secondary)
                    .lineLimit(1)
            }

            Image(systemName: "chevron.right")
                .font(.caption.weight(.bold))
                .foregroundColor(Color(uiColor: .tertiaryLabel))
        }
        .contentShape(Rectangle())
    }
}
