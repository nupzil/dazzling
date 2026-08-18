import os
import logging
from pathlib import Path
from typing import List, Dict, Tuple

from domain.value_objects import SupportedMediaType

logger = logging.getLogger(__name__)


class MediaFileDiscoverer:

    def scan_directory(self, source_dir: Path) -> List[Path]:
        if not os.path.isdir(source_dir):
            raise FileNotFoundError(f"Invalid media source directory: {source_dir}")
        media_paths = []
        # for entry in os.scandir(source_dir):
        #     if ".DS_Store" == Path(entry.path).name:
        #         continue
        #     smt = SupportedMediaType(entry.path)
        #     if entry.is_file() and smt.is_supported():
        #         media_paths.append(Path(entry.path))
        #     else:
        #         print(f"不支持的文件类型：[{smt.mimetype}] {entry.path}")
        for root, _, files in os.walk(source_dir):
            for file_name in files:
                if file_name == ".DS_Store":
                    continue
                file_path = Path(root) / file_name
                smt = SupportedMediaType(file_path)
                if smt.is_supported():
                    media_paths.append(file_path)
                else:
                    print(f"不支持的文件类型：[{smt.mimetype}] {file_path}")
        return media_paths

    def move_files_to_pending(self, file_paths: List[Path], target_dir: Path) -> Tuple[Dict[Path, Path], List[Path]]:
        os.makedirs(target_dir, exist_ok=True)
        successful_moves: Dict[Path, Path] = {}
        failed_moves: List[Path] = []
        for source_path in file_paths:
            dest_path = target_dir / source_path.name
            try:
                print(f"Infra: 尝试移动文件从 {source_path} 到 {dest_path}")
                # 跨磁盘会报错的
                os.rename(source_path, dest_path)
                successful_moves[source_path] = dest_path
            except Exception as e:
                print(f"Infra: 移动文件 {source_path} 失败: {e}")
                failed_moves.append(source_path)
        return successful_moves, failed_moves
