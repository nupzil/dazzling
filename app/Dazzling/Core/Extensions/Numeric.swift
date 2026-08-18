//
//  Created by Nupzil on 2026/3/24.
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

// MARK: - Numeric 高性能千分位 / 小数扩展
extension Numeric {
    /// 高性能千分位显示，可选小数位
    func formattedDecimal(fractionDigits: Int = 0) -> String {
        let formatter = NumberFormatter.cachedDecimal
        formatter.maximumFractionDigits = fractionDigits
        return formatter.string(for: self) ?? "\(self)"
    }
    
    /// 高性能货币显示
    func formattedCurrency(locale: Locale = .current) -> String {
        let formatter = NumberFormatter.cachedCurrency
        formatter.locale = locale
        return formatter.string(for: self) ?? "\(self)"
    }
    
    /// 高性能百分比显示
    func formattedPercent(fractionDigits: Int = 0) -> String {
        let formatter = NumberFormatter.cachedPercent
        formatter.maximumFractionDigits = fractionDigits
        return formatter.string(for: self) ?? "\(self)"
    }
}

// MARK: - NumberFormatter 缓存
extension NumberFormatter {
    static let cachedDecimal: NumberFormatter = {
        let f = NumberFormatter()
        f.numberStyle = .decimal
        f.locale = .current
        return f
    }()
    
    static let cachedCurrency: NumberFormatter = {
        let f = NumberFormatter()
        f.numberStyle = .currency
        f.locale = .current
        return f
    }()
    
    static let cachedPercent: NumberFormatter = {
        let f = NumberFormatter()
        f.numberStyle = .percent
        f.locale = .current
        return f
    }()
}

// MARK: - Int64 高性能字节 / bit 扩展
extension Int64 {
    
    /// 格式化为可读磁盘空间，单位自动选择 KB/MB/GB/TB
    func bytesToReadable() -> String {
        return ByteCountFormatter.cached.string(fromByteCount: self)
    }
    
    /// 格式化 bit 为可读磁盘空间
    func bitsToReadable() -> String {
        let bytes = self / 8
        return bytes.bytesToReadable()
    }
}

// MARK: - ByteCountFormatter 缓存
extension ByteCountFormatter {
    static let cached: ByteCountFormatter = {
        let f = ByteCountFormatter()
        f.allowedUnits = [.useKB, .useMB, .useGB, .useTB]
        f.countStyle = .file
        f.includesUnit = true
        f.includesCount = true
        f.isAdaptive = true
        return f
    }()
}
