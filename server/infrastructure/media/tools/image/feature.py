import imagehash
from PIL import Image
from dataclasses import dataclass

from infrastructure.media.tools.image.histogram import compute_histogram_rgb, compute_histogram
from infrastructure.media.tools.image.orb import orb_keypoint_to_dict, compute_orb


@dataclass
class ImageFeature:
    phash: str
    ahash: str
    dhash: str
    # orb_descriptors: bytes
    # rgb_color_hist: list[float]
    # gray_color_hist: list[float]
    # orb_keypoints: list[dict]


# 计算图片特征
def get_image_features(*, img_path: str) -> ImageFeature:
    img = Image.open(img_path)

    # 256 位的 hash 的 16 进制字符串形式
    phash_value = str(imagehash.phash(img, hash_size=16))
    ahash_value = str(imagehash.average_hash(img, hash_size=16))
    dhash_value = str(imagehash.dhash(img, hash_size=16))

    # rgb_color_hist = compute_histogram_rgb(img_path)
    # gray_color_hist = compute_histogram(img_path)
    # orb_keypoints_cv, orb_descriptors_np = compute_orb(img_path)
    #
    # if orb_keypoints_cv is None:
    #     processed_orb_keypoints = []
    # else:
    #     processed_orb_keypoints = [orb_keypoint_to_dict(kp) for kp in orb_keypoints_cv]
    #
    # if orb_descriptors_np is None:
    #     orb_descriptors_bytes = b''
    # else:
    #     orb_descriptors_bytes = orb_descriptors_np.tobytes()

    # 这里的返回值都是对标数据库方便存储的类型的，这个可以作为标准输出，后续可以接收外部转换
    return ImageFeature(
        ahash=ahash_value,
        phash=phash_value,
        dhash=dhash_value,
        # rgb_color_hist=rgb_color_hist,
        # gray_color_hist=gray_color_hist,
        # orb_keypoints=processed_orb_keypoints,
        # orb_descriptors=orb_descriptors_bytes,
    )
