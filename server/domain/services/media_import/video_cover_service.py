import cv2
import hashlib
import blurhash
import numpy as np
from dataclasses import dataclass
from typing import NamedTuple, List

from infrastructure.config import ConfigManager
from infrastructure.storage.oss import ObjectStorageSyncClient
from infrastructure.media.tools.image.sharpness import compute_sharpness_score


class VideoCoverResult(NamedTuple):
    blur_hash: str
    cover_sha1: str
    cover_object: str


@dataclass
class VideoCoverService:
    config_manager: ConfigManager
    object_storage_sync_client: ObjectStorageSyncClient

    def select_and_upload(self, frames: List[np.ndarray]) -> VideoCoverResult:
        # 目前第一个帧即使第一帧或者是第一个关键帧（如有）
        return self._encode_image_and_upload(frames[0])

    # TODO 重复计算了清晰度，后面优化
    def _select_best_cover(self, frames: List[np.ndarray]) -> np.ndarray:
        """
        选择封面图像的通用策略：
        1. 去除前几帧（避免黑屏）
        2. 去除色彩单一帧
        3. 从剩下帧中选择最清晰帧
        4. 若有多个同等清晰帧，选中位帧
        """
        if not frames:
            raise ValueError("没有可用帧")

        video_len = len(frames)
        middle_index = video_len // 2
        start = 3 if video_len > 5 else 0

        candidates = []
        for i in range(start, video_len):
            frame = frames[i]
            if self._is_low_color_variance(frame):
                continue
            sharpness = compute_sharpness_score(frame)
            candidates.append((i, sharpness))  # (原始索引, 清晰度)

        if not candidates:
            return frames[middle_index]  # 回退：直接选中间帧

        # 找到清晰度最高的帧（可能多个）
        max_score = max(s for _, s in candidates)
        top_candidates = [(i, s) for i, s in candidates if abs(s - max_score) < 1e-3]

        # 选距离视频中间位置最近的那帧
        top_candidates.sort(key=lambda x: abs(x[0] - middle_index))
        best_index = top_candidates[0][0]
        return frames[best_index]

    def _encode_image_and_upload(self, image: np.ndarray) -> VideoCoverResult:
        success, encoded = cv2.imencode(".jpg", image)
        if not success:
            raise ValueError("图像编码失败")
        image_bytes = encoded.tobytes()
        sha1 = hashlib.sha1(image_bytes).hexdigest()
        blur = self._compute_blurhash(image)
        object_name = f"{sha1}.jpg"
        self._upload_to_oss(image_bytes, object_name)
        return VideoCoverResult(
            blur_hash=blur,
            cover_sha1=sha1,
            cover_object=object_name,
        )

    def _upload_to_oss(self, data: bytes, object_name: str):
        config = self.config_manager.get_config()
        self.object_storage_sync_client.upload_bytes(
            data=data,
            object_key=object_name,
            bucket=config.minio_bucket,
        )

    def _is_low_color_variance(self, image: np.ndarray, threshold: float = 10.0) -> bool:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return gray.std() < threshold

    def _compute_blurhash(self, image: np.ndarray) -> str:
        if image.shape[2] != 3:
            raise ValueError("Only 3-channel RGB image supported")
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        resized = self._resize_for_blurhash(rgb)
        normalized = resized.astype("float32") / 255.0
        return blurhash.encode(normalized, components_x=4, components_y=3)

    def _resize_for_blurhash(self, image: np.ndarray, max_size: int = 100) -> np.ndarray:
        height, width = image.shape[:2]
        scale = min(max_size / width, max_size / height, 1.0)  # 不放大
        if scale < 1.0:
            new_size = (int(width * scale), int(height * scale))
            image = cv2.resize(image, new_size, interpolation=cv2.INTER_AREA)
        return image
