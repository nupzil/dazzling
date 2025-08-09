import abc
from abc import ABC, abstractmethod
from typing import Dict


class ObjectStorageSyncClient(abc.ABC):

    @abc.abstractmethod
    def object_exists(self, *, bucket: str, object_key: str) -> bool:
        pass

    @abc.abstractmethod
    def upload_file(self, *, bucket: str, object_key: str, file_path: str, overwrite: bool = False) -> None:
        """上传本地文件"""
        pass

    @abc.abstractmethod
    def upload_bytes(self, *, bucket: str, object_key: str, data: bytes, overwrite: bool = False) -> None:
        """上传内存数据"""
        pass

    @abc.abstractmethod
    async def delete_object(self, *, bucket: str, object_key: str) -> None:
        pass

    @abc.abstractmethod
    def move_object(self, *, source_bucket: str, target_bucket: str, source_key: str, target_key: str) -> None:
        """移动或重命名对象"""
        pass

    @abc.abstractmethod
    def download_to_path(self, *, bucket: str, object_key: str, file_path: str) -> None:
        """下载对象到指定文件路径"""
        pass


class ObjectStorageClient(abc.ABC):
    @abc.abstractmethod
    async def object_exists(self, *, bucket: str, object_key: str) -> bool:
        pass

    @abc.abstractmethod
    async def upload_file(self, *, bucket: str, object_key: str, file_path: str, overwrite: bool = False) -> None:
        pass

    @abc.abstractmethod
    async def upload_bytes(self, *, bucket: str, object_key: str, data: bytes, overwrite: bool = False) -> None:
        pass

    @abc.abstractmethod
    async def download_to_path(self, *, bucket: str, object_key: str, file_path: str) -> None:
        pass

    @abc.abstractmethod
    async def delete_object(self, *, bucket: str, object_key: str) -> None:
        pass

    @abc.abstractmethod
    async def generate_url(self, *, bucket: str, object_key: str, expires: int) -> str:
        pass

    @abc.abstractmethod
    async def generate_presigned_put(self, *, bucket: str, object_key: str, ttl_secs: int = 60 * 30) -> tuple[str, str]:
        pass

    @abc.abstractmethod
    async def generate_urls(self, *, bucket: str, object_keys: list[str], expires: int) -> Dict[str, str]:
        pass

    @abc.abstractmethod
    async def move_object(self, *, source_bucket: str, target_bucket: str, source_key: str, target_key: str) -> None:
        pass


class URLResolver(ABC):
    @abstractmethod
    async def resolve_url(self, bucket: str, object_name: str) -> str:
        pass
