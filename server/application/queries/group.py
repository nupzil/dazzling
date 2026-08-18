from dataclasses import dataclass
from textwrap import dedent
from typing import Any

from sqlalchemy import text

from application.contracts.queries.group import ListGroupQuery
from application.contracts.results import GroupStatsResult
from core import register_query_handler, HandlerProtocol
from infrastructure.config import ConfigManager
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory
from infrastructure.storage.media_storage import MediaPathResolver
from infrastructure.storage.oss import OSSURLResolver
from shared.utils import replace_url_prefix


@register_query_handler(ListGroupQuery)
@dataclass
class GroupStatsQuery(HandlerProtocol):
    config_manager: ConfigManager
    oss_url_resolver: OSSURLResolver
    media_path_resolver: MediaPathResolver
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, query: ListGroupQuery) -> list[GroupStatsResult]:
        async with self.unit_of_work_factory.create() as uow:
            sql = dedent(
                """
                WITH latest_media AS (
                    SELECT
                        mg.group_id,
                        m.id AS media_id,
                        ROW_NUMBER() OVER (PARTITION BY mg.group_id ORDER BY m.created_at DESC) AS rn
                    FROM media_groups mg
                             JOIN medias m ON mg.media_id = m.id
                    WHERE m.is_trashed = FALSE AND m.deleted_at IS NULL
                )
                SELECT
                    g.id,
                    g.name,
                    g.position,
                    g.created_at,
                    g.updated_at,
                    g.description,
                    MAX(cover_m.id) AS cover_id,
                    COUNT(DISTINCT CASE WHEN m.type = 'image' THEN m.id END) AS image_count,
                    COUNT(DISTINCT CASE WHEN m.type = 'video' THEN m.id END) AS video_count,
                    CASE
                        WHEN cover_m.type = 'image' THEN img.rel_path
                        ELSE NULL
                        END AS rel_path,
                    CASE
                        WHEN cover_m.type = 'video' THEN vid.cover_object
                        ELSE NULL
                        END AS cover_object
                FROM groups g
                         LEFT JOIN media_groups mg ON g.id = mg.group_id
                         LEFT JOIN medias m ON mg.media_id = m.id AND m.deleted_at IS NULL AND m.is_trashed = FALSE
                         LEFT JOIN latest_media lm ON lm.group_id = g.id AND lm.rn = 1
                         LEFT JOIN medias cover_m ON cover_m.id = COALESCE(g.cover_id, lm.media_id)
                         LEFT JOIN images img ON img.id = cover_m.content_id
                         LEFT JOIN videos vid ON vid.id = cover_m.content_id
                GROUP BY g.id, g.position, lm.media_id, cover_m.type, img.rel_path, vid.cover_object
                ORDER BY g.position DESC;
                """
            )

            result: dict[str, Any] = await uow.session.execute(text(sql))
            response: list[GroupStatsResult] = []

            config = self.config_manager.get_config()
            for row in result.mappings():
                cover_url = ""
                if row["rel_path"]:
                    cover_url = self.media_path_resolver.rel_path_to_url(rel_path=row["rel_path"])
                elif row["cover_object"]:
                    cover_url = await self.oss_url_resolver.resolve_url(
                        bucket=config.minio_bucket,
                        object_name=row["cover_object"],
                    )
                    cover_url = replace_url_prefix(cover_url, config.oss_public_url)

                response.append(
                    GroupStatsResult(
                        id=row["id"],
                        name=row["name"],
                        cover_url=cover_url,
                        position=row["position"],
                        cover_id=row["cover_id"],
                        created_at=row["created_at"],
                        updated_at=row["updated_at"],
                        description=row["description"],
                        image_count=row["image_count"],
                        video_count=row["video_count"],
                    )
                )

            return response
