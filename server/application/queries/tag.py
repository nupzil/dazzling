from textwrap import dedent
from typing import List, Any
from sqlalchemy import select, text
from dataclasses import dataclass

from application.contracts.queries import ListTagQuery
from core import register_query_handler, HandlerProtocol
from application.contracts.results import TagStatsResult
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory


@register_query_handler(ListTagQuery)
@dataclass
class TagStatsQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, query: ListTagQuery) -> list[TagStatsResult]:
        async with self.unit_of_work_factory.create() as uow:
            sql = dedent(
                """
                SELECT
                 t.id as id,
                 t.name as name,
                 t.created_at as created_at,
                 count(CASE WHEN m.type = 'image' THEN 1 END ) as image_count,
                 count(CASE WHEN m.type = 'video' THEN 1 END ) as video_count
                FROM tags t
                LEFT JOIN media_tags mt on t.id = mt.tag_id
                LEFT JOIN medias m on m.id = mt.media_id AND m.deleted_at IS NULL AND m.is_trashed = FALSE
                GROUP BY t.id, t.created_at
                ORDER BY t.created_at DESC
                """
            )

            result: dict[str, Any] = await uow.session.execute(text(sql))
            response: list[TagStatsResult] = []
            for row in result.mappings():
                response.append(
                    TagStatsResult(
                        id=row["id"],
                        name=row["name"],
                        created_at=row["created_at"],
                        image_count=row["image_count"],
                        video_count=row["video_count"],
                    )
                )

            return response
