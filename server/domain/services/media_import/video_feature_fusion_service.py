import dataclasses
import numpy as np
from typing import List, Union


@dataclasses.dataclass
class VideoFeatureFusionService:
    """
    mean      = 所有帧向量取平均
    max       = 每一维取最大值（MaxPooling）
    pca-k     = PCA 降维到 K 维后拼接或平均
    attention = 使用注意力机制（需要训练）
    topk-mean = 先按帧质量排序后选 Top-K 再平均
    first     = 仅使用第一个帧（如封面帧）
    """

    fusion_method: str = "mean"  # 平均融合简单有效，能降低噪声影响, 多数图像/视频特征任务默认使用它

    def fuse(self, frame_features: List[Union[np.ndarray, List[float]]]) -> List[float]:
        features: List[np.ndarray] = [np.asarray(f, dtype=np.float32) for f in frame_features]
        arr = np.stack(features, axis=0)
        if self.fusion_method == "mean":
            fused = np.mean(arr, axis=0)
        elif self.fusion_method == "max":
            fused = np.max(arr, axis=0)
        else:
            raise ValueError(f"Unsupported fusion method: {self.fusion_method}")
        return fused.tolist()

    def fuse_phash(self, hash_list: List[str]) -> str:
        return _merge_hashes_strict_equal_length(hash_list, "average")


def _merge_hashes_strict_equal_length(hash_list: list[str], method: str = "majority") -> str:
    """
    严格融合多个长度一致的 hex 哈希字符串，输出长度和输入一致。

    :param hash_list: List[str]，所有 hex 字符串长度必须相同
    :param method: "majority" 或 "average"
    :return: hex字符串，长度和输入一致
    """
    if not hash_list:
        raise ValueError("hash_list 不能为空")

    # 检查所有输入哈希长度一致
    hash_len = len(hash_list[0])
    for h in hash_list:
        if len(h) != hash_len:
            raise ValueError("所有输入哈希长度必须一致")

    input_bits = hash_len * 4  # 每个hex字符4位

    # 转成 bit 数组
    bits_arrays = []
    for h in hash_list:
        bits = bin(int(h, 16))[2:].zfill(input_bits)
        bits_arrays.append(np.array([int(b) for b in bits], dtype=np.float32))

    bits_matrix = np.stack(bits_arrays)  # shape = (N, input_bits)

    if method == "majority":
        merged_bits = (np.sum(bits_matrix, axis=0) >= (bits_matrix.shape[0] / 2)).astype(np.uint8)
    elif method == "average":
        merged_bits = (np.mean(bits_matrix, axis=0) >= 0.5).astype(np.uint8)
    else:
        raise ValueError("method 只能是 'majority' 或 'average'")

    bit_str = "".join(map(str, merged_bits))
    return hex(int(bit_str, 2))[2:].zfill(hash_len)
