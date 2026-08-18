//
//  Created by Nupzil on 2026/3/27.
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

import UIKit

final class ZoomContainerView: UIScrollView {
    var viewportInsets: UIEdgeInsets = .zero {
        didSet {
            if oldValue != self.viewportInsets {
                self.updateLayout()
            }
        }
    }

    var isZoomEnabled: Bool = true {
        didSet {
            pinchGestureRecognizer?.isEnabled = self.isZoomEnabled
            self.doubleTapGesture.isEnabled = self.isZoomEnabled
        }
    }

    private(set) var zoomableView: UIView?
    private var lastBoundsSize: CGSize = .zero
    private var contentIntrinsicSize: CGSize = .zero

    private lazy var doubleTapGesture: UITapGestureRecognizer = {
        let tap = UITapGestureRecognizer(target: self, action: #selector(handleDoubleTap(_:)))
        tap.numberOfTapsRequired = 2
        return tap
    }()

    override init(frame: CGRect) {
        super.init(frame: frame)
        self.setupScrollView()
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }
    
    override func layoutSubviews() {
        super.layoutSubviews()
        guard bounds.size != self.lastBoundsSize else { return }
        self.lastBoundsSize = bounds.size
        self.updateLayout()
    }

    private func setupScrollView() {
        self.delegate = self
        self.bouncesZoom = true
        self.maximumZoomScale = 3.0
        self.minimumZoomScale = 1.0
        self.showsVerticalScrollIndicator = false
        self.showsHorizontalScrollIndicator = false
        self.addGestureRecognizer(self.doubleTapGesture)
    }
    
    func configure(with view: UIView, intrinsicSize: CGSize) {
        guard self.zoomableView !== view else { return }
        self.zoomableView?.removeFromSuperview()
        
        self.addSubview(view)
        self.zoomableView = view
        if self.contentIntrinsicSize != intrinsicSize {
            self.setContentSize(intrinsicSize)
        }
    }
    
    func setContentSize(_ size: CGSize) {
        guard self.contentIntrinsicSize != size else { return }
        self.contentIntrinsicSize = size
        if zoomScale != 1.0 {
            setZoomScale(1.0, animated: false)
        }
        self.updateLayout()
    }
    
    private func updateLayout() {
        guard let zoomableView, self.contentIntrinsicSize != .zero, bounds.size != .zero else { return }

        let rect = MediaLayout.containerFrame(
            imageSize: self.contentIntrinsicSize,
            containerSize: self.bounds.size,
            contentInsets: self.viewportInsets
        )
        
        
        zoomableView.frame = rect
        self.contentSize = rect.size
    }

    private func centerContent() {
        guard let zoomableView else { return }
        
        let boundsSize = bounds.size
        let visibleWidth = boundsSize.width
        let visibleHeight = boundsSize.height - self.viewportInsets.top - self.viewportInsets.bottom
           
        var frame = zoomableView.frame
        
        // 如果内容宽度小于可见宽度，则居中；否则 origin.x 为 0
        frame.origin.x = max(0, (visibleWidth - frame.width) / 2)
           
        // 如果内容高度小于可见高度，则在 contentInsets 范围内居中
        let yOffset = max(0, (visibleHeight - frame.height) / 2)
        frame.origin.y = self.viewportInsets.top + yOffset
        
        zoomableView.frame = frame
    }
}

extension ZoomContainerView: UIScrollViewDelegate {
    func viewForZooming(in scrollView: UIScrollView) -> UIView? {
        return self.zoomableView
    }
        
    func scrollViewDidZoom(_ scrollView: UIScrollView) {
        let offsetX = max((scrollView.bounds.width - scrollView.contentSize.width) * 0.5, 0)
        let offsetY = max((scrollView.bounds.height - scrollView.contentSize.height) * 0.5, 0)

        self.zoomableView?.center = CGPoint(
            x: scrollView.contentSize.width * 0.5 + offsetX,
            y: scrollView.contentSize.height * 0.5 + offsetY
        )
    }
    
    @objc private func handleDoubleTap(_ gesture: UITapGestureRecognizer) {
        if self.zoomScale > self.minimumZoomScale {
            self.setZoomScale(self.minimumZoomScale, animated: true)
        } else {
            let location = gesture.location(in: self.zoomableView)
            let zoomRect = self.zoomRectForScale(self.maximumZoomScale, withCenter: location)
            self.zoom(to: zoomRect, animated: true)
        }
    }
    
    private func zoomRectForScale(_ scale: CGFloat, withCenter center: CGPoint) -> CGRect {
        var zoomRect = CGRect.zero
        zoomRect.size.height = self.bounds.size.height / scale
        zoomRect.size.width = self.bounds.size.width / scale
        
        zoomRect.origin.x = center.x - (zoomRect.size.width / 2.0)
        zoomRect.origin.y = center.y - (zoomRect.size.height / 2.0)
        return zoomRect
    }
}
