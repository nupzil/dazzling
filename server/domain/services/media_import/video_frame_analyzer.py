import cv2
import logging
import imagehash
import numpy as np
from PIL import Image
from dataclasses import dataclass
from typing import List, Optional

from infrastructure.tracing import Timer
from infrastructure.media.tools.video.metadata import VideoMetadata
from infrastructure.media.similarity_engine import SimilarityService
from infrastructure.media.tools.image.sharpness import compute_sharpness_score
from infrastructure.media.tools.video.scene import get_scene_change_timestamps

_logger = logging.getLogger(__name__)


@dataclass
class FrameAnalysisResult:
    # 帧序号
    index: int
    # 256 位 16 进制字符串
    phash: str
    # 图像内容
    image: np.ndarray
    # VGG 向量
    vgg_vec: List[float]
    # resNet 向量
    resnet_vec: List[float]
    # 清晰度分数
    sharpness: float
    # 该帧在视频中的时间点
    timestamp: float


@dataclass
class VideoAnalysisResult:
    # 关键帧 vgg 特征维度
    vgg_dimension: int
    resnet_dimension: int
    # 关键帧列表（第一个帧是第一帧或者第一个关键帧）
    frames: List[np.ndarray]
    # 所有关键帧的 vgg 特征集合
    vgg_features: List[List[float]]
    # 所有关键帧的 resNet 特征集合
    resnet_features: List[List[float]]
    # 所有关键帧的 pHash 集合
    phash_list: List[str]
    # 所有关键帧的 清晰度 打分集合
    sharpness_scores: List[float]
    # 所有关键帧的 Model 集合
    frame_models: List[FrameAnalysisResult]


@dataclass
class VideoFrameAnalyzer:
    similarity_service: SimilarityService

    def analyze(self, file_path: str, metadata: VideoMetadata) -> VideoAnalysisResult:
        """
        1. PySceneDetect + cv2.VideoCapture 提取 np.ndarray 图像帧
        2. 对图像帧进行计算：VGG 特征、清晰度打分
        3. 组装 VideoFrameFeature 和 VideoAnalysisResult 返回值
        """
        timer = Timer()
        timer.mark("init")
        first_keyframe_ts, scene_tss = sample_video_frames_simplified(file_path, metadata.duration)
        timer.mark(f"\033[91m计算取帧时间点\033[0m 预计{len(scene_tss)}个帧")
        all_target_tss_set = set(scene_tss)
        all_target_tss_set.add(first_keyframe_ts)  # set会自动处理重复

        # 转换为列表并排序，确保时间顺序
        all_target_tss_sorted = sorted(list(all_target_tss_set))

        extracted_frames_raw = extract_frame_at_timestamps(file_path, metadata.duration, all_target_tss_sorted)
        timer.mark(f"\033[91m提取关键帧\033[0m ")

        # 原始时间戳列表可能包含因范围问题而被跳过的 None，所以需要基于实际提取到的有效帧进行索引
        valid_frame_count = 0
        filtered_results: List[FrameAnalysisResult] = []
        for i, frame in enumerate(extracted_frames_raw):
            if frame is not None:
                current_timestamp = all_target_tss_sorted[i]

                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(rgb_frame)
                phash = str(imagehash.phash(pil_image, hash_size=16))

                score = compute_sharpness_score(image=frame)

                vgg = self.similarity_service.extractor_feature(input_=rgb_frame, feature_type="vgg")
                resnet = self.similarity_service.extractor_feature(input_=rgb_frame, feature_type="resnet")
                filtered_results.append(
                    FrameAnalysisResult(
                        image=frame,
                        phash=phash,
                        vgg_vec=vgg,
                        resnet_vec=resnet,
                        sharpness=score,
                        index=valid_frame_count,
                        timestamp=current_timestamp,
                    )
                )
                valid_frame_count += 1
                timer.mark(f"\033[91m第 {valid_frame_count} 帧的特征计算完成\033[0m ")

        return VideoAnalysisResult(
            vgg_dimension=self.similarity_service.vgg_dimension,
            resnet_dimension=self.similarity_service.resnet_dimension,
            frames=[item.image for item in filtered_results],
            sharpness_scores=[item.sharpness for item in filtered_results],
            vgg_features=[item.vgg_vec for item in filtered_results],
            resnet_features=[item.resnet_vec for item in filtered_results],
            frame_models=filtered_results,
            phash_list=[item.phash for item in filtered_results],
        )


def extract_frame_at_timestamps(path: str, duration: float, timestamps: List[float]) -> List[Optional[np.ndarray]]:
    """
    从视频中提取指定时间点（秒）的帧。

    Args:
        :param path: (str): 视频文件的路径。
        :param duration: ffmpeg 获取的视频长度
        :param timestamps: (List[float]): 一个浮点数列表，表示要提取帧的时间点（秒）。

    Returns:
        List[Optional[np.ndarray]]: 一个包含 NumPy 数组（表示帧图像）的列表。
                                    如果某个时间点无法提取帧，则对应位置为 None。
                                    帧图像格式为 BGR。
    """
    cap = cv2.VideoCapture(path)

    if not cap.isOpened():
        raise ValueError(f"致命错误: 无法打开视频文件 '{path}'。请检查路径或文件完整性。")

    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps == 0:
        cap.release()
        raise ValueError(f"致命错误: 视频 '{path}' 的帧率为 0。无法计算帧序号。")

    # 存储提取到的帧
    extracted_frames: List[Optional[np.ndarray]] = [None] * len(timestamps)

    # 为了效率，先将所有目标时间点转换为帧序号，并去重排序
    # 因为跳转到帧序号是精确的，我们可以一次性处理所有需要的帧
    frames_to_extract_info = []  # (frame_index, original_timestamp_index)

    # 使用一个集合来跟踪已经处理过的帧序号，避免重复跳转和读取
    processed_frame_indices = set()

    for i, ts in enumerate(timestamps):
        # 确保时间点在视频范围内
        if ts < 0 or ts > (duration if duration > 0 else (frame_count / fps)):  # 优先使用ffprobe的时长
            print(f"警告: 请求的时间点 {ts:.2f} 秒超出视频 '{path}' 的有效范围。跳过此帧。")
            continue

        # 将时间点转换为帧序号
        # round() 可以确保更接近的帧序号，但向下取整 (int()) 也是常见做法
        frame_index = int(ts * fps)

        # 确保帧序号在有效范围内
        if frame_index >= frame_count:
            frame_index = frame_count - 1  # 如果计算出最后一个点刚好越界，取视频最后一帧

        # 避免重复添加到处理列表
        if frame_index not in processed_frame_indices:
            frames_to_extract_info.append((frame_index, i))
            processed_frame_indices.add(frame_index)

    # 根据帧序号排序，这样可以顺序地跳转和读取，提高效率
    frames_to_extract_info.sort()

    for frame_idx, original_ts_idx in frames_to_extract_info:
        # 设置视频当前位置到指定的帧
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)

        # 读取帧
        ret, frame = cap.read()

        if ret:
            # 将读取到的帧存入对应的原始时间戳位置
            extracted_frames[original_ts_idx] = frame
        else:
            print(f"警告: 无法读取帧序号 {frame_idx} (对应时间点 {timestamps[original_ts_idx]:.2f} 秒)。")

    cap.release()
    return extracted_frames


def sample_video_frames_simplified(video_path: str, duration: float) -> tuple[float, List[float]]:
    """
    关键帧提前策略：
    1. 相信关键帧，设置上下限：上限 100 下限 10
    2. 如果超出上限，则均匀的从集合中获取上限数目的帧
    3. 如果小于下限，则拼加均匀取 10 帧
    4. 排序去重
    """

    MIN_FRAMES_LOWER_LIMIT = 10
    MAX_FRAMES_UPPER_LIMIT = 100

    # 1. 获取所有原始关键帧
    raw_keyframes_ts = get_scene_change_timestamps(video_path, threshold=27.0, min_scene_len_sec=2.0)
    first_keyframe_for_cover: float = 0.0  # 默认设置为视频第一帧
    if raw_keyframes_ts:
        # 如果有关键帧，则第一个关键帧就是 raw_keyframes_ts 的第一个元素
        first_keyframe_for_cover = raw_keyframes_ts[0]
    # 2. 处理关键帧数量超出上限的情况
    if len(raw_keyframes_ts) > MAX_FRAMES_UPPER_LIMIT:
        # 如果原始关键帧太多，则对它们进行均匀稀疏化，提取 MAX_FRAMES_UPPER_LIMIT 个
        # 这里的 uniform_sample_timestamps 用法是：在 raw_keyframes_ts 的时间范围内，均匀取 MAX_FRAMES_UPPER_LIMIT 个点
        # 注意：这里需要一个能从现有时间戳列表中均匀选择的函数，而不是简单的linspace
        # 由于我们想要简化，最简单的方式是直接在 sorted(raw_keyframes_ts) 上进行均匀索引采样
        step = len(raw_keyframes_ts) / MAX_FRAMES_UPPER_LIMIT
        selected_indices = [int(i * step) for i in range(MAX_FRAMES_UPPER_LIMIT)]
        final_selected_timestamps = [raw_keyframes_ts[idx] for idx in selected_indices]
    # 3. 处理关键帧数量低于下限的情况
    elif len(raw_keyframes_ts) < MIN_FRAMES_LOWER_LIMIT:
        # 补充均匀采样帧
        uniform_ts_for_fill = uniform_sample_timestamps(duration, MIN_FRAMES_LOWER_LIMIT)

        # 合并所有关键帧和补充的均匀帧，使用 set() 去重
        # 这里是 set() 去重，不考虑近似重复
        combined_ts = sorted(list(set(raw_keyframes_ts + uniform_ts_for_fill)))

        # 最终截断到 MAX_FRAMES_UPPER_LIMIT，以防合并后数量超标（虽然概率小）
        final_selected_timestamps = combined_ts[:MAX_FRAMES_UPPER_LIMIT]
    # 4. 关键帧数量在上下限之间的情况
    else:
        # 直接使用所有原始关键帧（已排序且去重）
        final_selected_timestamps = raw_keyframes_ts[:]
    # 最终确保排序和去重
    return first_keyframe_for_cover, sorted(list(set(final_selected_timestamps)))


def uniform_sample_timestamps(duration: float, count: int) -> List[float]:
    if count <= 0:
        return []
    if count == 1:
        return [0.0]  # 如果只取一个，取视频开始
    # 生成 count 个均匀分布的点，包含0和duration
    return list(np.linspace(0.0, duration, num=count, endpoint=True))
