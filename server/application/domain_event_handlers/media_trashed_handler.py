from core import register_event_handler, HandlerProtocol
from domain.events.events import MediaTrashedEvent
from domain.repositories.group_repo import IGroupRepository
from domain.repositories.media_repo import IMediaRepository
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory


@register_event_handler(MediaTrashedEvent)
class MediaTrashedEventHandler(HandlerProtocol):
    group_repo: IGroupRepository
    media_repo: IMediaRepository
    unit_of_work_factory: UnitOfWorkFactory

    """
    如果移入回收站的媒体时某个分组的封面, 则需要将其无效掉, 并且当媒体恢复时也无需还原
    """

    async def handle(self, event: MediaTrashedEvent) -> None:
        async with self.unit_of_work_factory.create() as uow:
            group_media_map = await self.group_repo.get_group_media_map(uow.session, media_ids=event.media_ids)
            if not group_media_map:
                return
            all_group_ids = [e[0] for e in group_media_map]
            entities = await self.group_repo.get_many(uow.session, group_ids=all_group_ids)
            group_map_dict = dict(group_media_map)
            for entity in entities:
                media_ids_for_group = group_map_dict.get(entity.id, [])
                if media_ids_for_group:
                    entity.on_media_trashed(media_ids_for_group)
                    await self.group_repo.save(uow.session, group=entity)
