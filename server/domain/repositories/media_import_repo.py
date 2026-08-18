from abc import ABC, abstractmethod

from infrastructure.persistence.models import Media, Video, VideoFeature, VideoFrameFeature, ImageFeature, Image


class IMediaImportRepository(ABC):

    @abstractmethod
    def insert_image_media(self, *, media: Media, image: Image, image_feature: ImageFeature) -> None: ...

    @abstractmethod
    def insert_video_media(self, *, media: Media, video: Video,
                           video_feature: VideoFeature, frame_features: list[VideoFrameFeature]) -> None: ...

    @abstractmethod
    def exists_by_sha1(self, sha1_hash: str) -> bool: ...

    @abstractmethod
    def save_import_error(self, *, error_info: dict) -> None: ...
