from dataclasses import dataclass
from sqlalchemy.orm import aliased
from sqlalchemy import or_, select, and_, update, exists

from infrastructure.persistence.models.import_task_error import ImportTaskError
from shared.enums import TaskStatus, MediaType
from infrastructure.persistence.unit_of_work import SyncUnitOfWorkFactory
from infrastructure.persistence.models import Media, Image, ImageFeature, VideoFeature, VideoFrameFeature, Video, Task


@dataclass
class ImportRepository:
    uow_factory: SyncUnitOfWorkFactory

    def mark_processing(self, task_id: int, *, message: str):
        with self.uow_factory.create() as uow:
            stmt = update(Task).where(Task.id == task_id).values(status=TaskStatus.PROCESSING, message=message)
            uow.session.execute(stmt)

    def update_progress(self, task_id: int, *, message: str, success_count: int = 0, fail_count: int = 0) -> bool:
        if success_count == 0 and fail_count == 0:
            return False
        with self.uow_factory.create() as uow:
            stmt = select(Task).where(Task.id == task_id).with_for_update()
            result: Task = uow.session.execute(stmt).scalar_one_or_none()
            if result is None:
                return False

            # 不能直接在 Model 上修改
            entity = result.to_entity()

            # 计算最新状态
            entity.message = message
            entity.add_fail(fail_count) if fail_count > 0 else None
            entity.add_success(success_count) if success_count > 0 else None

            stmt = (
                update(Task)
                .where(Task.id == task_id)
                .values(
                    status=entity.status,
                    message=entity.message,
                    fail=Task.fail + fail_count,
                    success=Task.success + success_count,
                )
            )
            uow.session.execute(stmt)
            return True

    def insert_image_media(self, *, media: Media, image: Image, image_feature: ImageFeature):
        with self.uow_factory.create() as uow:
            uow.session.add(media)
            uow.session.add(image)
            uow.session.add(image_feature)

    def save_import_error_info(self, *, error_info: dict):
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

    def contains_by_sha1(self, sha1_hash) -> bool:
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
