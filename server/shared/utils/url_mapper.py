from urllib.parse import urlparse, urlunparse


def replace_url_prefix(url: str, new_prefix: str) -> str:
    """
    替换 URL 的 scheme + netloc 为 new_prefix，同时在新 prefix 后面保留原 URL 的完整 path。

    参数:
        url: 原始 URL，例如 "http://minio:9000/media/abc.jpg"
        new_prefix: 新前缀，例如 "https://your.host/static"

    返回:
        结果 URL，例如 "https://your.host/static/media/abc.jpg"
    """
    parsed_url = urlparse(url)
    parsed_prefix = urlparse(new_prefix)

    if parsed_prefix.path.endswith("/"):
        new_path = parsed_prefix.path + parsed_url.path.lstrip("/")
    else:
        new_path = parsed_prefix.path + "/" + parsed_url.path.lstrip("/")

    new_url = parsed_url._replace(
        scheme=parsed_prefix.scheme,
        netloc=parsed_prefix.netloc,
        path=new_path,
    )

    return urlunparse(new_url)
