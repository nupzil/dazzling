import os
from pathlib import Path

import magic
import mimetypes
from typing import Optional

from shared.enums import MediaType
from shared.constants import normalize_extension

_SUPPORTED_IMAGE_MIME_TYPES = [
    "image/png",
    "image/jpeg",
    # "image/webp",
    # "image/avif",
    # "image/heic",
    # "image/heif",
    # "image/x-raw",
    # "image/tiff",
    # "image/bmp",
    # "image/gif",
    # "image/svg+xml",
]

_SUPPORTED_VIDEO_MIME_TYPES = [
    "video/mp4",
    # iOS 不原生支持 avi 格式
    # 不支持流媒体播放，必须完整下载后才能播放
    "video/avi",
    # Apple 的 M4V 视频格式, 通常与与 mp4 差不多，但是如果其使用了 Apple 的 DRM 加密，这时非 iTunes 无法播放。
    "video/x-m4v",
    # 它是一种老牌、灵活但偏 Apple 生态的视频封装格式。某种来说 MP4 是 QuickTime 格式的标准化版本。
    # 其兼容性不如 MP4
    "video/quicktime",
    # mkv
    "video/x-matroska",
]


class SupportedMediaType:

    def __init__(self, file_path: str):
        self.file_path = os.path.abspath(file_path)
        self.mimetype = magic.from_file(self.file_path, mime=True)

    def is_image(self) -> bool:
        return self.mimetype in _SUPPORTED_IMAGE_MIME_TYPES

    def is_video(self) -> bool:
        return self.mimetype in _SUPPORTED_VIDEO_MIME_TYPES

    def is_supported(self) -> bool:
        return self.mimetype in _SUPPORTED_IMAGE_MIME_TYPES or self.mimetype in _SUPPORTED_VIDEO_MIME_TYPES

    def media_type(self) -> MediaType:
        if self.is_image():
            return MediaType.IMAGE
        elif self.is_video():
            return MediaType.VIDEO
        else:
            raise NotImplementedError()

    def guess_extension(self) -> Optional[str]:
        extension = mimetypes.guess_extension(self.mimetype)
        if extension:
            return normalize_extension(extension)

        if self.mimetype == "video/x-m4v":
            return normalize_extension(".m4v")

        if self.mimetype == "video/quicktime":
            return normalize_extension(".mov")

        if self.mimetype == "video/x-matroska":
            return normalize_extension(".mkv")

        suffix = normalize_extension(Path(self.file_path).suffix)
        if suffix:
            return suffix
        raise ValueError(f"Failed to detect mimetype for {self.file_path}")
