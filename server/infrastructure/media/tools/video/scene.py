from typing import List

from scenedetect import detect, ContentDetector


def get_scene_change_timestamps(
    video_path: str, threshold: float = 27.0, min_scene_len_sec: float = 2.0
) -> List[float]:
    scene_list = detect(video_path=video_path, detector=ContentDetector(threshold=threshold))

    scene_ts = []
    for start, end in scene_list:
        end_time = end.get_seconds()
        start_time = start.get_seconds()
        if end_time - start_time >= min_scene_len_sec:
            scene_ts.append(start_time)

    return scene_ts
