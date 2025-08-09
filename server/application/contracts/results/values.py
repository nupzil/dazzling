from typing import List
from dataclasses import dataclass


from infrastructure.persistence.models import Media, Image, Tag, Group, Video


@dataclass
class ImageMediaAggregate:
    media: Media
    image: Image
    tags: List[Tag]
    groups: List[Group]

    @staticmethod
    def from_model(media: Media) -> "ImageMediaAggregate":
        """
        :param media: 注意此处的 Media 需要是 selectionload 或 join 后的，裸 Media 不行
        :return:
        """
        return ImageMediaAggregate(
            media=media,
            tags=media.tags,
            image=media.image,
            groups=media.groups,
        )


@dataclass
class VideoMediaAggregate:
    media: Media
    video: Video
    tags: List[Tag]
    groups: List[Group]

    @staticmethod
    def from_model(media: Media) -> "VideoMediaAggregate":
        """
        :param media: 注意此处的 Media 需要是 selectionload 或 join 后的，裸 Media 不行
        :return:
        """
        return VideoMediaAggregate(
            media=media,
            tags=media.tags,
            video=media.video,
            groups=media.groups,
        )
