import shutil
from pathlib import Path

from infrastructure.config import ConfigManager
from domain.value_objects import SupportedMediaType
from infrastructure.storage.media_storage.media_path_resolver import MediaPathResolver


class MediaStorageFS:
    def __init__(self, config_manager: ConfigManager):
        config = config_manager.get_config()
        self.base_dir = Path(config.media_storage_path)
        self.path_resolver = MediaPathResolver(config_manager=config_manager)

    def save(self, *, sha1: str, smt: SupportedMediaType) -> str:
        rel_path = self.build_rel_path(sha1=sha1, smt=smt)
        full_path = self.base_dir / rel_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        # 如果文件系统上已经存在，则视为成功
        if full_path.exists():
            return rel_path
        shutil.copyfile(smt.file_path, full_path)
        return rel_path

    def build_rel_path(self, sha1: str, smt: SupportedMediaType) -> str:
        return self.path_resolver.to_rel_path(sha1=sha1, smt=smt)

    def delete(self, *, rel_path: str) -> None:
        full_path = self.get_full_path(rel_path)
        if full_path.exists():
            full_path.unlink()

    def copy_to(self, *, rel_path: str, target_path: Path):
        full_path = self.get_full_path(rel_path)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(full_path, target_path)

    def get_full_path(self, rel_path: str) -> Path:
        return self.base_dir / rel_path
