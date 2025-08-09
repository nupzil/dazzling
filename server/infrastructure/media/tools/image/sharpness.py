from typing import List

import cv2
import numpy as np


def compute_sharpness_score(image: np.ndarray) -> float:
    """
    计算图像清晰度得分（Laplacian 方差），值越大越清晰
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def compute_avg_sharpness_from_scores(scores: List[float]) -> float:
    """
    给定每帧的清晰度分数，计算平均清晰度
    """
    if not scores:
        return 0.0
    return round(float(np.mean(scores)), 2)


def compute_avg_sharpness_score(frames: List[np.ndarray]) -> float:
    """
    批量计算图像清晰度得分均值
    """
    if not frames:
        return 0.0
    scores = [compute_sharpness_score(f) for f in frames]
    return round(float(np.mean(scores)), 2)


def compute_sharpness_score_from_file(path: str) -> float:
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError(f"图像读取失败: {path}")
    return float(cv2.Laplacian(img, cv2.CV_64F).var())
