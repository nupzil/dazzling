import os
import magic
from PIL import Image
from dataclasses import dataclass

from infrastructure.media.tools.image.hashing import get_blurhash, get_sha1
from infrastructure.media.tools.image.sharpness import compute_sharpness_score_from_file


@dataclass
class ImageMetadata:
    sha1: str
    width: int
    height: int
    file_name: str
    file_size: int
    mime_type: str
    extension: str  # 带点
    blur_hash: str
    sharpness_score: float


def get_image_info(image_path: str) -> ImageMetadata:
    # 检查文件是否存在
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"文件 {image_path} 不存在。")

    # 获取文件大小（字节）
    file_size = os.path.getsize(image_path)

    # 获取文件名
    file_name = os.path.basename(image_path)

    # 获取文件扩展名（小写）
    extension = os.path.splitext(image_path)[1].lower()

    # 获取 MIME 类型（基于文件内容）
    mime_type = magic.from_file(image_path, mime=True)

    # 获取图片宽度和高度
    with Image.open(image_path) as img:
        width, height = img.size

    sha1 = get_sha1(file_path=image_path)

    blur_hash = get_blurhash(image_path=image_path)

    score = compute_sharpness_score_from_file(image_path)

    return ImageMetadata(
        sha1=sha1,
        width=width,
        height=height,
        file_name=file_name,
        file_size=file_size,
        mime_type=mime_type,
        extension=extension,
        blur_hash=blur_hash,
        sharpness_score=score,
    )
