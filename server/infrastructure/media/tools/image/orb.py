from typing import Optional, Any

import cv2
import numpy as np


def orb_keypoint_to_dict(kp):
    return {
        "pt": kp.pt,
        "size": kp.size,
        "angle": kp.angle,
        "response": kp.response,
        "octave": kp.octave,
        "class_id": kp.class_id,
    }


def compute_orb(img_path: str) -> [Optional[list[Any]], Optional[np.array]]:
    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Image not found or unreadable: {img_path}")
    # 初始化 ORB 检测器
    orb = cv2.ORB.create()
    # 检测关键点并计算描述符
    # descriptors 是 numpy 数组，形状为 (n_keypoints, 32)，每个描述符 32 字节（256 位）
    keypoints, descriptors = orb.detectAndCompute(img, None)

    if keypoints:
        return keypoints, descriptors
    return None, descriptors
