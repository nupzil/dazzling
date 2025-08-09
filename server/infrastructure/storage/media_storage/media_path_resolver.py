import base64
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from domain.value_objects import SupportedMediaType
from infrastructure.config import ConfigManager
from infrastructure.signing import generate_signed_url


@dataclass
class MediaPathResolver:
    config_manager: ConfigManager

    def to_rel_path(self, *, sha1: str, smt: SupportedMediaType) -> str:
        raw_bytes = bytes.fromhex(sha1)
        b64 = base64.urlsafe_b64encode(raw_bytes).rstrip(b"=").decode()
        return f"{smt.media_type().value}s/{sha1[:6]}/{b64}.{smt.guess_extension()}"

    def rel_path_to_abs_path(self, rel_path: str) -> Path:
        config = self.config_manager.get_config()
        return config.media_storage_path / rel_path

    def rel_path_to_url(self, *, rel_path: str, ttl_sec: Optional[int] = None) -> str:
        config = self.config_manager.get_config()
        ttl_sec = ttl_sec or config.url_ttl
        signed = generate_signed_url(path=Path(rel_path).as_posix(), secret=config.sign_secret, ttl_sec=ttl_sec)
        return f"{config.assets_public_url}/{signed}"
