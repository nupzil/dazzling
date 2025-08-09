import os
import hashlib
import blurhash
import imagehash
from PIL import Image


def phash(url: str) -> str:
    img = Image.open(url)
    return str(imagehash.phash(img).hash)


def ahash(url: str) -> str:
    img = Image.open(url)
    return str(imagehash.average_hash(img).hash)


def dhash(url: str) -> str:
    img = Image.open(url)
    return str(imagehash.dhash(img).hash)


# 获取图片的 sha1 hash
def get_sha1(file_path: str):
    sha1 = hashlib.sha1()
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(8192)
            if not chunk:
                break
            sha1.update(chunk)
    return sha1.hexdigest()


# 重要的参数是 components_x 与 components_y target_width 影响不大，只影响速度
def get_blurhash(image_path: str, target_width: int = 50) -> str:
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")

    with Image.open(image_path) as img:
        img = img.convert("RGB")

        original_width, original_height = img.size
        aspect_ratio = original_height / original_width
        target_height = max(1, int(target_width * aspect_ratio))

        img = img.resize((target_width, target_height), Image.LANCZOS)

        pixels = list(img.getdata())
        pixel_matrix = [pixels[i * target_width : (i + 1) * target_width] for i in range(target_height)]

        blur_hash = blurhash.encode(pixel_matrix, components_x=5, components_y=5)
        return blur_hash
