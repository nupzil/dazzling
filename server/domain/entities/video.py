from datetime import datetime

from dataclasses import dataclass

from shared.utils.resolution import get_resolution_level
from shared.enums import ResolutionLevel


@dataclass
class VideoEntity:
    id: int
    sha1: str
    width: int
    height: int
    file_size: int
    file_name: str
    mime_type: str
    extension: str
    duration: float

    rel_path: str
    blur_hash: str
    cover_object: str

    codec: str
    bitrate: int
    frame_count: int
    frame_rate: float
    container_format: str
    sharpness_score: float
    created_at: datetime

    @property
    def resolution_level(self) -> ResolutionLevel:
        return get_resolution_level(width=self.width, height=self.height)

    def estimate_video_compression_ratio(self):
        """
        简化估算未压缩大小（以 YUV 4:2:0 格式，12 bits/pixel）
        """
        total_frames = self.duration * self.frame_rate
        uncompressed_bits_per_frame = self.width * self.height * 12
        uncompressed_size = (uncompressed_bits_per_frame * total_frames) / 8  # bits -> bytes
        return round(uncompressed_size / self.file_size, 2)
