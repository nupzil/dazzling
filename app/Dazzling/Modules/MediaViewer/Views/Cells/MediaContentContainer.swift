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

import AVFoundation
import Kingfisher
import UIKit

class MediaContainerView: UIView {
    private(set) lazy var imageView = MediaClippingView()
    
    private lazy var videoPreviewView: VideoPreviewView = {
        let view = VideoPreviewView()
        view.isHidden = true
        return view
    }()
    
    override init(frame: CGRect) {
        super.init(frame: frame)
        setupViews()
    }
    
    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }
    
    private func setupViews() {
        addSubview(imageView)
        addSubview(videoPreviewView)
        imageView.contentMode = .scaleAspectFill
        
        imageView.snp.makeConstraints { make in
            make.edges.equalToSuperview()
        }
        videoPreviewView.snp.makeConstraints { make in
            make.edges.equalToSuperview()
        }
    }
    
    func prepareForReuse() {
        imageView.imageView.kf.cancelDownloadTask()
        imageView.imageView.image = nil
        
        videoPreviewView.isHidden = true
        videoPreviewView.attach(player: nil)
    }
    
    func attach(player: AVPlayer?) {
        videoPreviewView.attach(player: player)
    }
    
    func configure(with media: MediaEntity) {
        videoPreviewView.isHidden = !media.type.isVideo
        if !media.type.isVideo {
            videoPreviewView.attach(player: nil)
        }
        imageView.configure(with: media)
    }
}
