from datetime import datetime
from dataclasses import dataclass

from shared.enums import ResolutionLevel, QualityGrade
from shared.utils.resolution import get_resolution_level


@dataclass
class ImageEntity:
    id: int
    sha1: str
    width: int
    height: int
    extension: str
    blur_hash: str
    file_size: int
    file_name: str
    mime_type: str
    rel_path: str
    sharpness_score: float
    created_at: datetime

    @property
    def resolution_level(self) -> ResolutionLevel:
        return get_resolution_level(width=self.width, height=self.height)

    @staticmethod
    def compute_quality_grade(width: int, height: int, sharpness_score: float) -> QualityGrade:
        resolution = width * height

        # 简单示例阈值，需要根据实际数据调试
        if resolution < 200_000 or sharpness_score < 50:
            return QualityGrade.low
        elif resolution < 1_000_000:
            if sharpness_score < 100:
                return QualityGrade.normal
            else:
                return QualityGrade.retina
        elif resolution < 4_000_000:
            if sharpness_score < 150:
                return QualityGrade.retina
            else:
                return QualityGrade.retina_plus
        else:
            # 超高清，大分辨率且清晰度高
            if sharpness_score > 200:
                return QualityGrade.ultra
            else:
                return QualityGrade.retina_plus

    # 估算图片的压缩程度
    def compression_ratio(self, channels=3, bytes_per_channel=1) -> float:
        uncompressed_size = self.width * self.height * channels * bytes_per_channel
        ratio = uncompressed_size / self.file_size
        return ratio
