//
//  Created by Nupzil on 2026/4/27.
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

extension Int64 {
    /// 将字节数转换为人类可读的字符串 (如: 1.25 TB)
    var diskSizeString: String {
        let byteCount = Double(self)
        let units = ["B", "KB", "MB", "GB", "TB", "PB", "EB"]
        
        // 处理 0 的情况
        guard byteCount > 0 else { return "0 B" }
        
        // 计算指数：log1024(byteCount)
        let index = Int(floor(log(byteCount) / log(1024)))
        
        // 防止数组越界
        let safeIndex = Swift.min(index, units.count - 1)
        let value = byteCount / pow(1024, Double(safeIndex))
        
        // 如果是 B，不保留小数；其他保留 2 位
        if safeIndex == 0 {
            return "\(Int(value)) B"
        } else {
            return String(format: "%.2f %@", value, units[safeIndex])
        }
    }
}
