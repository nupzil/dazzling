//
//  Created by Nupzil on 2026/4/26.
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

import Charts
import SwiftUI

struct StorageHistory: Identifiable {
    let id = UUID()
    let month: String
    let sizeGB: Double
}

struct MonthlyActivity: Identifiable {
    let id = UUID()
    let month: String
    let photos: Int
    let videos: Int

    var total: Int { photos + videos }
}

struct MonthlyEngagement: Identifiable {
    let id = UUID()
    let month: String
    let views: Int
    let clicks: Int
    let favorites: Int

    var score: Int {
        views + clicks * 2 + favorites * 5
    }
}

enum QualityTier: String, CaseIterable, Plottable {
    //  8K/4K + HDR + 高码率。库中的核心收藏，具备未来的长久生命力。
    case master = "Master"
    // 1080P/2K。标准的当代高质量内容，画质细腻。
    case highDef = "High-Def"
    // 720P。勉强及格，但在大屏幕上会有颗粒感。
    case standard = "Standard"
    // 480P及以下。通常是旧手机录制或网络搬运的低质素材。
    case legacy = "Legacy"

    var color: Color {
        switch self {
        case .master: return .orange
        case .highDef: return .orange.opacity(0.7)
        case .standard: return .orange.opacity(0.4)
        case .legacy: return Color(.systemGray4)
        }
    }

    var primitivePlottable: String {
        rawValue
    }
}

struct TierData: Identifiable {
    let id = UUID()
    let tier: QualityTier
    let count: Int
}

struct Hashtag: Identifiable {
    let id = UUID()
    let text: String
    let count: Int
    let color: Color
}

struct FeatureEngagement: Identifiable {
    let id = UUID()
    let text: String // 特征标签
    let count: Int // 拥有的资产总数
    let viewCount: Int // 点击浏览次数
    let favoriteCount: Int // 收藏次数

    // 计算出的互动得分 (权重：收藏x5 + 浏览x1)
    var engagementScore: Int {
        (favoriteCount * 5) + viewCount
    }
}

/// Analysis 主页面
struct AnalysisView: View {
    @ObservedObject var viewModel: AnalysisViewModel

    var historyData: [StorageHistory] = [
        .init(month: "11月", sizeGB: 420),
        .init(month: "12月", sizeGB: 450),
        .init(month: "1月", sizeGB: 580),
        .init(month: "2月", sizeGB: 610),
        .init(month: "3月", sizeGB: 750),
        .init(month: "4月", sizeGB: 856)
    ]

    let monthlyData: [MonthlyActivity] = [
        .init(month: "5月", photos: 120, videos: 10),
        .init(month: "6月", photos: 150, videos: 25),
        .init(month: "7月", photos: 300, videos: 45), // 暑假高峰
        .init(month: "8月", photos: 280, videos: 40),
        .init(month: "9月", photos: 110, videos: 15),
        .init(month: "10月", photos: 240, videos: 30),
        .init(month: "11月", photos: 90, videos: 5),
        .init(month: "12月", photos: 210, videos: 50),
        .init(month: "1月", photos: 180, videos: 20),
        .init(month: "2月", photos: 350, videos: 60), // 春节高峰
        .init(month: "3月", photos: 140, videos: 15),
        .init(month: "4月", photos: 165, videos: 22)
    ]

    let tierData: [TierData] = [
        .init(tier: .master, count: 320), // 4K HDR
        .init(tier: .highDef, count: 850), // 1080P
        .init(tier: .standard, count: 420), // 720P
        .init(tier: .legacy, count: 120) // 480P/Web
    ]

    let featureInteractionData: [FeatureEngagement] = [
        .init(text: "代码截图", count: 1200, viewCount: 150, favoriteCount: 2), // 生产力，但互动低
        .init(text: "猫咪", count: 450, viewCount: 2200, favoriteCount: 180), // 核心兴趣，互动极高
        .init(text: "旅行", count: 850, viewCount: 900, favoriteCount: 45), // 高频浏览
        .init(text: "美食", count: 620, viewCount: 400, favoriteCount: 12), // 中等
        .init(text: "日落", count: 120, viewCount: 650, favoriteCount: 88), // 低产出高关注
        .init(text: "运动", count: 340, viewCount: 120, favoriteCount: 5)
    ]
    let mockEngagement: [MonthlyEngagement] = [
        .init(month: "5月", views: 120, clicks: 45, favorites: 12),
        .init(month: "6月", views: 160, clicks: 60, favorites: 18),
        .init(month: "7月", views: 220, clicks: 85, favorites: 25),
        .init(month: "8月", views: 180, clicks: 70, favorites: 20),
        .init(month: "9月", views: 260, clicks: 110, favorites: 35),
        .init(month: "10月", views: 300, clicks: 130, favorites: 42),
        .init(month: "11月", views: 280, clicks: 120, favorites: 38),
        .init(month: "12月", views: 340, clicks: 150, favorites: 50),
        .init(month: "1月", views: 310, clicks: 140, favorites: 45),
        .init(month: "2月", views: 360, clicks: 165, favorites: 55),
        .init(month: "3月", views: 400, clicks: 180, favorites: 62),
        .init(month: "4月", views: 420, clicks: 200, favorites: 70)
    ]

    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                StorageOverviewChart()

                AnalysisCard(title: "存储增长趋势", subtitle: "基于历史入库数据的容量变化轨迹，用于预估未来存储需求") {
                    ChartStateContainer(
                        count: historyData.count,
                        minRequired: 2,
                        placeholder: AnyView(
                            ChartPlaceholderView(icon: "chart.line.uptrend.xyaxis", color: .blue, text: "暂无数据")
                        ),
                        insufficient: AnyView(
                            InsufficientDataView(icon: "chart.line.uptrend.xyaxis", color: .blue, minCount: 3)
                        )
                    ) {
                        StorageTrendChart(data: historyData, themeColor: .blue)

                            .transition(.opacity.combined(with: .scale(scale: 0.95)))
                    }
                    .frame(height: 200)
                }

                AnalysisCard(title: "用户活跃趋势", subtitle: "统计在应用内的浏览、点击与使用频率变化，反映整体活跃度") {
                    ChartStateContainer(
                        count: historyData.count,
                        minRequired: 2,
                        placeholder: AnyView(
                            ChartPlaceholderView(icon: "hand.tap.fill", color: .indigo, text: "暂无数据")
                        ),
                        insufficient: AnyView(
                            InsufficientDataView(icon: "hand.tap.fill", color: .indigo, minCount: 3)
                        )
                    ) {
                        EngagementTrendChart(data: mockEngagement, themeColor: .indigo)

                            .transition(.opacity.combined(with: .scale(scale: 0.95)))
                    }
                    .frame(height: 200)
                }

                AnalysisCard(title: "媒体新增趋势", subtitle: "按时间维度统计新增媒体数量，反映内容增长节奏与活跃周期") {
                    ChartStateContainer(
                        count: monthlyData.count,
                        minRequired: 2,
                        placeholder: AnyView(
                            ChartPlaceholderView(icon: "chart.bar.fill", color: .purple, text: "暂无数据")
                        ),
                        insufficient: AnyView(
                            InsufficientDataView(icon: "chart.bar.fill", color: .purple, minCount: 3)
                        )
                    ) {
                        MediaActivityChart(data: monthlyData, themeColor: .purple)

                            .transition(.opacity.combined(with: .scale(scale: 0.95)))
                    }
                    .frame(height: 200)
                }

                AnalysisCard(title: "媒体质量分布", subtitle: "基于分辨率、编码与元数据等指标评估的媒体质量结构分布") {
                    ChartStateContainer(
                        count: tierData.count,
                        minRequired: 2,
                        placeholder: AnyView(
                            ChartPlaceholderView(icon: "chart.pie.fill", color: .orange, text: "暂无数据")
                        ),
                        insufficient: AnyView(
                            InsufficientDataView(icon: "chart.pie.fill", color: .orange, minCount: 3)
                        )
                    ) {
                        QualityDistributionChart(data: tierData)

                            .transition(.opacity.combined(with: .scale(scale: 0.95)))
                    }
                    .frame(height: 200)
                }

                AnalysisCard(title: "内容偏好分布", subtitle: "基于浏览与收藏等行为提取的高互动标签，反映用户兴趣偏好") {
                    ChartStateContainer(
                        count: tierData.count,
                        minRequired: 2,
                        placeholder: AnyView(
                            ChartPlaceholderView(icon: "bolt.heart.fill", color: .pink, text: "暂无数据")
                                .frame(height: 200)
                        ),
                        insufficient: AnyView(
                            InsufficientDataView(icon: "bolt.heart.fill", color: .pink, minCount: 3)
                                .frame(height: 200)
                        )
                    ) {
                        FeaturePreferenceChart(data: featureInteractionData, themeColor: .pink)
                            .transition(.opacity.combined(with: .scale(scale: 0.95)))
                    }
                }

                AnalysisCard(title: "热门标签排行", subtitle: "按使用频率排序的高频标签，展示当前内容结构的核心分布") {
                    ChartStateContainer(
                        count: viewModel.hotTags.count,
                        minRequired: 2,
                        placeholder: AnyView(
                            ChartPlaceholderView(icon: "bubbles.and.sparkles.fill", color: .teal, text: "暂无数据")
                                .frame(height: 200)
                        ),
                        insufficient: AnyView(
                            InsufficientDataView(icon: "bubbles.and.sparkles.fill", color: .teal, minCount: 3)
                                .frame(height: 200)
                        )
                    ) {
                        HashtagRankingChart(themeColor: .teal)
                            .transition(.opacity.combined(with: .scale(scale: 0.95)))
                    }
                }

                Spacer(minLength: 25)
            }
            .padding(.top, 10)
        }
        .environmentObject(viewModel)
        .background(Color(.systemGroupedBackground))
    }
}

struct AnalysisCard<Content: View>: View {
    let title: String
    let subtitle: String?
    @ViewBuilder let content: Content

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            VStack(alignment: .leading, spacing: 4) {
                Text(title)
                    .font(.system(size: 15, weight: .semibold))
                if let subtitle {
                    Text(subtitle)
                        .font(.system(size: 12))
                        .foregroundColor(.secondary)
                }
            }
            content
        }
        .padding(16)
        .background(Color(.secondarySystemGroupedBackground))
        .cornerRadius(14)
        .padding(.horizontal)
    }
}

struct ChartStateContainer<Content: View>: View {
    let count: Int
    let minRequired: Int

    let content: Content
    let placeholder: AnyView
    let insufficient: AnyView

    init(count: Int, minRequired: Int = 3, placeholder: AnyView, insufficient: AnyView, @ViewBuilder content: () -> Content) {
        self.count = count
        self.content = content()
        self.minRequired = minRequired
        self.placeholder = placeholder
        self.insufficient = insufficient
    }

    var body: some View {
        Group {
            if count == 0 {
                placeholder
            } else if count < minRequired {
                insufficient
            } else {
                content
            }
        }
    }
}

struct ChartPlaceholderView: View {
    let icon: String
    let color: Color
    let text: String

    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 12)
                .fill(color.opacity(0.06))

            VStack(spacing: 10) {
                Image(systemName: icon)
                    .font(.system(size: 28))
                    .foregroundColor(color.opacity(0.7))

                Text(text)
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
        }
        .overlay(
            VStack {
                ForEach(0 ..< 4) { _ in
                    Spacer()
                    Divider().opacity(0.4)
                }
            }
            .padding(.vertical, 10)
            .allowsHitTesting(false)
        )
    }
}

struct InsufficientDataView: View {
    let icon: String
    let color: Color
    let minCount: Int

    var body: some View {
        VStack(spacing: 10) {
            Image(systemName: icon)
                .font(.system(size: 18))
                .foregroundColor(color.opacity(0.6))

            Text("数据样本不足")
                .font(.system(size: 13, weight: .medium))

            Text("至少需要 \(minCount) 条记录才能生成有效分析")
                .font(.system(size: 11))
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }
}
