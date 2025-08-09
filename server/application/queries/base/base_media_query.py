from sqlalchemy import select, text
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Union, Literal, Optional, Set, Dict, Any

from shared.enums import MediaType
from application.contracts.results import MediaResult
from infrastructure.persistence.models import Media, Image, Video
from application.assembler.media_response_assembler import MediaResponseAssembler


class BaseMediaQueryService:
    def __init__(self, media_response_assembler: MediaResponseAssembler):
        self.media_response_assembler = media_response_assembler

    async def _get_media_details_for_ids(
        self,
        session: AsyncSession,
        ids: List[int],
        id_type: Union[Literal["image"], Literal["media"], Literal["video"]] = "media",
        only_load: Optional[Set[MediaType]] = None,
    ) -> List[MediaResult]:
        if not ids:
            return []
        if only_load and len(only_load) > 1:
            raise ValueError("当前只支持加载一种类型（image 或 video）")
        options = [
            selectinload(Media.tags),
            selectinload(Media.groups),
        ]
        if not only_load or MediaType.IMAGE in only_load:
            options.append(selectinload(Media.image))
        if not only_load or MediaType.VIDEO in only_load:
            options.append(selectinload(Media.video))

        stmt = select(Media).options(*options)

        if id_type == "media":
            stmt = stmt.where(Media.id.in_(ids))
        elif id_type == "image":
            stmt = stmt.join(Media.image).where(Image.id.in_(ids))
        elif id_type == "video":
            stmt = stmt.join(Media.video).where(Video.id.in_(ids))
        else:
            raise ValueError(f"Unsupported id_type: {id_type}")
        items = (await session.execute(stmt)).scalars().all()
        # 建立 id 到 item 的映射
        item_map = {item.id: item for item in items}

        # 按 ids 顺序重组 items
        sorted_items = [item_map[id_] for id_ in ids if id_ in item_map]
        return await self.media_response_assembler.to_media_response(items=sorted_items)

    async def _get_media_list_response(
        self, session: AsyncSession, *, list_sql: str, count_sql: str, params: Dict[str, Any]
    ) -> List[MediaResult]:
        # 不支持并发
        ids_task = await session.execute(text(list_sql), params=params)
        total_task = await session.execute(text(count_sql), params=params)
        ids = [row[0] for row in ids_task]

        if not ids:
            return [], total_task.scalar_one()
        return (await self._get_media_details_for_ids(session=session, ids=ids)), total_task.scalar_one()
