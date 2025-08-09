from typing import List
from dataclasses import dataclass

from shared.object_values import EntityRef
from application.contracts.results import (
    ImageResult,
    ImageMediaResult,
    VideoResult,
    VideoMediaResult,
    MediaResult,
)
from application.contracts.results.values import ImageMediaAggregate, VideoMediaAggregate
from shared.enums import ResolutionLevel, MediaType
from infrastructure.config import ConfigManager
from infrastructure.storage.oss import OSSURLResolver
from infrastructure.persistence.models import Media, Image, Video
from infrastructure.storage.media_storage import MediaPathResolver
from shared.utils.url_mapper import replace_url_prefix


@dataclass
class MediaResponseAssembler:
    config_manager: ConfigManager
    oss_url_resolver: OSSURLResolver
    media_path_resolver: MediaPathResolver

    async def to_image_media_response(self, *, agg: ImageMediaAggregate) -> ImageMediaResult:
        image = await self.to_image_response(model=agg.image)
        return ImageMediaResult(
            image=image,
            id=agg.media.id,
            type=agg.media.type.value,
            created_at=agg.media.created_at,
            updated_at=agg.media.updated_at,
            trashed_at=agg.media.trashed_at,
            deleted_at=agg.media.deleted_at,
            favorite_at=agg.media.favorite_at,
            is_trashed=agg.media.is_trashed,
            is_favorite=agg.media.is_favorite,
            description=agg.media.description or "",
            tags=[EntityRef(id=v.id, name=v.name) for v in agg.tags],
            groups=[EntityRef(id=v.id, name=v.name) for v in agg.groups],
        )

    async def to_video_media_response(self, *, agg: VideoMediaAggregate) -> VideoMediaResult:
        video = await self.to_video_response(model=agg.video)
        return VideoMediaResult(
            video=video,
            id=agg.media.id,
            type=agg.media.type.value,
            created_at=agg.media.created_at,
            updated_at=agg.media.updated_at,
            trashed_at=agg.media.trashed_at,
            deleted_at=agg.media.deleted_at,
            favorite_at=agg.media.favorite_at,
            is_trashed=agg.media.is_trashed,
            is_favorite=agg.media.is_favorite,
            description=agg.media.description or "",
            tags=[EntityRef(id=v.id, name=v.name) for v in agg.tags],
            groups=[EntityRef(id=v.id, name=v.name) for v in agg.groups],
        )

    async def to_video_response(self, *, model: Video) -> VideoResult:
        config = self.config_manager.get_config()
        # 这个 url 已经是网关 url 了
        url = self.media_path_resolver.rel_path_to_url(rel_path=model.rel_path)
        cover_url = await self.oss_url_resolver.resolve_url(
            bucket=config.minio_bucket,
            object_name=model.cover_object,
        )
        cover_url_gateway = replace_url_prefix(cover_url, config.oss_public_url)
        return VideoResult(
            url=url,
            cover_image=cover_url_gateway,
            id=model.id,
            sha1=model.sha1,
            file_size=model.file_size,
            file_name=model.file_name,
            width=model.width,
            height=model.height,
            duration=model.duration,
            mime_type=model.mime_type,
            extension=model.extension,
            blur_hash=model.blur_hash,
            frame_rate=model.frame_rate,
            bitrate=model.bitrate,
            format=model.container_format,
            codec=model.codec,
            frame_count=model.frame_count,
            sharpness_score=model.sharpness_score or 0.0,
            resolution=ResolutionLevel(model.resolution_level.value),
            created_at=model.created_at,
        )

    async def to_image_response(self, *, model: Image) -> ImageResult:
        # 这个 url 已经是网关 url 了
        url = self.media_path_resolver.rel_path_to_url(rel_path=model.rel_path)
        return ImageResult(
            url=url,
            id=model.id,
            sha1=model.sha1,
            file_size=model.file_size,
            file_name=model.file_name,
            width=model.width,
            height=model.height,
            mime_type=model.mime_type,
            extension=model.extension,
            blur_hash=model.blur_hash,
            resolution=ResolutionLevel(model.resolution_level.value),
            sharpness_score=model.sharpness_score,
            created_at=model.created_at,
        )

    async def to_media_response(self, *, items: List[Media]) -> List[MediaResult]:
        response: List[MediaResult] = []
        for media in items:
            if media.type == MediaType.IMAGE:
                response.append(await self.to_image_media_response(agg=ImageMediaAggregate.from_model(media)))
            elif media.type == MediaType.VIDEO:
                response.append(await self.to_video_media_response(agg=VideoMediaAggregate.from_model(media)))
            else:
                raise NotImplementedError(f"没有实现此类型的转换器 [{media.type}]")
        return response
