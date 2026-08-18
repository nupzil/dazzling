from dataclasses import dataclass
from sqlalchemy import or_, select, and_, update, exists
from sqlalchemy.dialects.postgresql import insert

import shared.enums
from domain.repositories.media_import_repo import IMediaImportRepository
from infrastructure.persistence.models.import_task_error import ImportTaskError
from infrastructure.persistence.models.media_stats import MediaSignals
from shared.enums import TaskStatus, MediaType
from infrastructure.persistence.unit_of_work import SyncUnitOfWorkFactory
from infrastructure.persistence.models import Media, Image, ImageFeature, VideoFeature, VideoFrameFeature, Video, Task


@dataclass
class MediaImportRepository(IMediaImportRepository):
    uow_factory: SyncUnitOfWorkFactory

    def insert_image_media(self, *, media: Media, image: Image, image_feature: ImageFeature):
        with self.uow_factory.create() as uow:
            uow.session.add(media)
            uow.session.add(image)
            uow.session.add(image_feature)

    def save_import_error(self, *, error_info: dict):
        with self.uow_factory.create() as uow:
            uow.session.add(ImportTaskError.create(error_info=error_info))

    def insert_video_media(
        self,
        *,
        media: Media,
        video: Video,
        video_feature: VideoFeature,
        frame_features: list[VideoFrameFeature],
    ):
        with self.uow_factory.create() as uow:
            uow.session.add(media)
            uow.session.add(video)
            uow.session.add(video_feature)
            [uow.session.add(f) for f in frame_features]
            uow.session.flush()
            stmt = (
                insert(MediaSignals)
                .values(media_id=media.id, media_type=media.type)
                .on_conflict_do_nothing()
            )
            uow.session.execute(stmt)

    def exists_by_sha1(self, sha1_hash) -> bool:
        with self.uow_factory.create() as uow:
            stmt = (
                select(1)
                .where(
                    or_(
                        and_(
                            Media.type == MediaType.IMAGE,
                            exists().where(and_(Image.id == Media.content_id, Image.sha1 == sha1_hash)),
                        ),
                        and_(
                            Media.type == MediaType.VIDEO,
                            exists().where(and_(Video.id == Media.content_id, Video.sha1 == sha1_hash)),
                        ),
                    )
                )
                .limit(1)
            )
            return uow.session.execute(stmt).first() is not None
