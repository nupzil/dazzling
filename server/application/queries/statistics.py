import os
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent
from typing import List, Final, Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from application.contracts.queries import MediaStatsQuery, MediaLibraryStatisticsQuery
from application.contracts.results.statistics import MediaStatsResult2, MediaStatDistributions, DataBucket, \
    MediaLibraryStatisticsResult, MediaCategoryStats
from core import register_query_handler, HandlerProtocol
from infrastructure.persistence.unit_of_work import UnitOfWorkFactory


_HOST_ROOT: Final = Path("/host-root")  # 宿主根挂载点（只读挂载）
_FALLBACK_PATH: Final = Path("/")  # 开发环境或未挂载时的根目录


def get_available_disk_bytes() -> int:
    """
    返回宿主机（或当前系统）剩余可用空间，单位：字节
    - 在挂载了 `-v /Users:/host-root` 的容器里：统计 /host-root
    - 否则：统计 /
    """
    stat_path = _HOST_ROOT if _HOST_ROOT.is_dir() else _FALLBACK_PATH
    stat = os.statvfs(stat_path)

    # f_bavail * f_frsize = 实际可给非特权进程使用的可用字节数
    return stat.f_bavail * stat.f_frsize


@register_query_handler(MediaStatsQuery)
@dataclass
class MediaStatsQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, query: MediaStatsQuery) -> MediaStatsResult2:
        async with self.unit_of_work_factory.create() as uow:
            stmt = text(
                dedent(
                    """
                WITH base AS (
                    SELECT
                        m.id,
                        m.type,
                        m.created_at,
                        m.is_trashed,
                        m.is_favorite,
                        m.deleted_at,

                        /* 把 images / videos 的度量列直接拉进来，方便聚合 */
                        i.file_size                       AS image_size,
                        v.file_size                       AS video_size,
                        v.duration                        AS video_duration,

                        /* 预判布尔字段，后面 FILTER 用 */
                        NOT EXISTS (
                            SELECT 1 FROM media_groups mg
                            WHERE mg.media_id = m.id
                        )                                 AS is_ungrouped,

                        NOT EXISTS (
                            SELECT 1 FROM media_tags mt
                            WHERE mt.media_id = m.id
                        )                                 AS is_untagged
                    FROM medias  m
                    LEFT JOIN images i  ON m.content_id = i.id AND m.type = 'image'
                    LEFT JOIN videos v  ON m.content_id = v.id AND m.type = 'video'
                )
                SELECT
                    /* ——— 全局计数 ——— */
                    COUNT(*)                                   AS total_media_count,
                    COUNT(*) FILTER (WHERE type = 'image')     AS total_image_count,
                    COUNT(*) FILTER (WHERE type = 'video')     AS total_video_count,

                    /* ——— 大小 / 时长总和与平均 ——— */
                    COALESCE(SUM(image_size), 0)               AS total_image_size,
                    COALESCE(SUM(video_size), 0)               AS total_video_size,
                    COALESCE(AVG(image_size)::float8, 0)               AS avg_image_size,
                    COALESCE(AVG(video_size)::float8, 0)               AS avg_video_size,

                    COALESCE(SUM(video_duration), 0)           AS total_video_duration,
                    COALESCE(AVG(video_duration)::float8, 0)           AS avg_video_duration,

                     /* ——— 未分组 / 未打标签 ——— */
                    COUNT(*) FILTER (WHERE is_ungrouped)                        AS ungrouped_media_count,
                    COUNT(*) FILTER (WHERE is_untagged)                         AS untagged_media_count,
                    COUNT(*) FILTER (WHERE is_ungrouped AND is_untagged)        AS ungrouped_and_untagged_count,

                    /* ——— 近 7 天新增 ——— */
                    COUNT(*) FILTER (
                        WHERE type = 'image' AND created_at >= NOW() - INTERVAL '7 days'
                    )                                         AS new_images_last_7_days,
                    COUNT(*) FILTER (
                        WHERE type = 'video' AND created_at >= NOW() - INTERVAL '7 days'
                    )                                         AS new_videos_last_7_days,

                    /* ——— 收藏 ——— */
                    COUNT(*) FILTER (WHERE is_favorite AND type = 'image')     AS favorite_image_count,
                    COUNT(*) FILTER (WHERE is_favorite AND type = 'video')     AS favorite_video_count,

                    /* ——— 回收站 ——— */
                    COUNT(*) FILTER (WHERE is_trashed )                         AS trash_count,

                    /* ——— 特征表磁盘占用 ———（调用一次即可） */
                    (SELECT pg_total_relation_size('image_features'))  AS image_features_size,
                    (SELECT pg_total_relation_size('video_features'))  AS video_features_size,

                    /* ——— 标签 / 分组 总数 ——— */
                    (SELECT COUNT(*) FROM tags)               AS tag_count,
                    (SELECT COUNT(*) FROM groups)             AS group_count
                FROM base
                WHERE deleted_at IS NULL
                """
                )
            )
            result = (await uow.session.execute(stmt)).first()
            stats = await self.get_other_distribution(uow.session)
            size_dist = await self.get_size_distribution(uow.session)
            duration_dist = await self.get_duration_distribution(uow.session)
            return MediaStatsResult2(
                disk_available=get_available_disk_bytes(),
                tag_count=result.tag_count,
                group_count=result.group_count,
                trash_count=result.trash_count,
                total_image_size=result.total_image_size,
                total_video_size=result.total_video_size,
                image_feature_size=result.image_features_size,
                video_feature_size=result.video_features_size,
                total_image_count=result.total_image_count,
                total_video_count=result.total_video_count,
                favorite_image_count=result.favorite_image_count,
                favorite_video_count=result.favorite_video_count,
                ungrouped_media_count=result.ungrouped_media_count,
                untagged_media_count=result.untagged_media_count,
                ungrouped_and_untagged_count=result.ungrouped_and_untagged_count,
                new_images_last_7_days=result.new_images_last_7_days,
                new_videos_last_7_days=result.new_videos_last_7_days,
                avg_image_size=result.avg_image_size,
                avg_video_size=result.avg_video_size,
                avg_video_duration=result.avg_video_duration,
                tag_usage_distribution=stats.tag_usage_distribution,
                image_format_distribution=stats.image_format_distribution,
                video_codec_distribution=stats.video_codec_distribution,
                video_format_distribution=stats.video_format_distribution,
                video_fps_distribution=stats.video_fps_distribution,
                image_resolution_distribution=stats.image_resolution_distribution,
                video_resolution_distribution=stats.video_resolution_distribution,
                video_size_distribution=size_dist,
                video_duration_distribution=duration_dist,
            )

    async def get_size_distribution(self, session: AsyncSession, buckets: int = 100) -> List[DataBucket]:
        sql = dedent(
            """
            WITH limits AS (
              SELECT
                MIN(videos.file_size)::float8 / 1024.0 / 1024 AS min_mb,
                MAX(videos.file_size)::float8 / 1024.0 / 1024 AS max_mb
              FROM videos
              JOIN medias on medias.content_id = videos.id
              WHERE medias.deleted_at IS NULL
            ),
            bucketed AS (
              SELECT width_bucket(v.file_size::float8 / 1024 / 1024, l.min_mb, l.max_mb, :buckets) AS bucket_id,
                     v.file_size::float8 / 1024 / 1024 AS size_mb
              FROM videos v
              JOIN medias on medias.content_id = v.id
              CROSS JOIN limits l
              WHERE medias.deleted_at IS NULL
            ),
            bucket_stats AS (
              SELECT
                bucket_id,
                MIN(size_mb) AS min_mb,
                MAX(size_mb) AS max_mb,
                COUNT(*)     AS count
              FROM bucketed
              GROUP BY bucket_id
            )
            SELECT
              bucket_id,
              ROUND(min_mb)::int AS min_mb,
              ROUND(max_mb)::int AS max_mb,
              count,
              CONCAT(ROUND(min_mb)::int, '–', ROUND(max_mb)::int, 'MB') AS label
            FROM bucket_stats
            ORDER BY bucket_id;
            """
        )
        rows = (await session.execute(text(sql), {"buckets": buckets})).mappings().all()
        return [
            DataBucket(
                bucket_id=row.bucket_id,
                min_value=row.min_mb,
                max_value=row.max_mb,
                count=row.count,
                label=row.label,
            )
            for row in rows
        ]

    async def get_duration_distribution(self, session: AsyncSession, buckets: int = 100) -> List[DataBucket]:
        sql = dedent(
            """
            WITH limits AS (
              SELECT
                MIN(duration)::float8 AS min_sec,
                MAX(duration)::float8 AS max_sec
              FROM videos
              JOIN medias on medias.content_id = videos.id
              WHERE medias.deleted_at IS NULL
            ),
            bucketed AS (
              SELECT width_bucket(duration::float8, l.min_sec, l.max_sec, :buckets) AS bucket_id,
                     duration::float8 AS size_sec,
                     l.min_sec,
                     l.max_sec
              FROM videos v
              JOIN medias on medias.content_id = v.id
              CROSS JOIN limits l
              WHERE medias.deleted_at IS NULL
            ),
            bucket_stats AS (
              SELECT
                bucket_id,
                MIN(size_sec) AS min_val,
                MAX(size_sec) AS max_val,
                COUNT(*)      AS count
              FROM bucketed
              GROUP BY bucket_id
            ),
            buckets_with_edges AS (
              SELECT *,
                     (max_sec - min_sec) / :buckets AS step,
                     min_sec + bucket_id * (max_sec - min_sec) / :buckets AS bucket_upper
              FROM bucket_stats, limits
            )
            SELECT
              bucket_id,
              ROUND(min_val)::int AS min_sec,
              ROUND(max_val)::int AS max_sec,
              count,
              bucket_upper
            FROM buckets_with_edges
            ORDER BY bucket_id;
            """
        )
        rows = (await session.execute(text(sql), {"buckets": buckets})).mappings().all()
        return [
            DataBucket(
                bucket_id=row.bucket_id,
                min_value=row.min_sec,
                max_value=row.max_sec,
                count=row.count,
                label=self.format_duration_label(row.bucket_upper),
            )
            for row in rows
        ]

    def format_duration_label(self, seconds: float) -> str:
        seconds = int(round(seconds))
        if seconds < 60:
            return f"<{seconds} sec"
        elif seconds < 3600:
            minutes = seconds // 60
            secs = seconds % 60
            if secs == 0:
                return f"<{minutes} min"
            else:
                return f"<{minutes} min {secs} sec"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            if minutes == 0:
                return f"<{hours} hr"
            else:
                return f"<{hours} hr {minutes} min"

    async def get_other_distribution(self, session: AsyncSession) -> MediaStatDistributions:
        sql = dedent(
            """
            /* ---------- 一次查询返回 1 行，7 列 ---------- */
            SELECT
                /* 1) 标签使用分布 (最多 100 条) */
                (
                    SELECT COALESCE(jsonb_agg(jsonb_build_array(name, cnt) ORDER BY cnt DESC), '[]'::jsonb)
                    FROM (
                        SELECT t.name, COUNT(*) AS cnt
                        FROM media_tags mt
                        JOIN tags       t  ON t.id = mt.tag_id
                        JOIN medias     m  ON m.id = mt.media_id
                        WHERE m.deleted_at IS NULL
                        GROUP BY t.name
                        ORDER BY cnt DESC
                        LIMIT 100
                    ) tag_sub
                ) AS tag_usage_distribution,

                /* 2) 图片格式分布 (mimetype) */
                (
                    SELECT COALESCE(jsonb_agg(jsonb_build_array(mime_type, cnt) ORDER BY cnt DESC), '[]'::jsonb)
                    FROM (
                        SELECT mime_type, COUNT(*) AS cnt
                        FROM images
                        JOIN medias     m  ON m.content_id = images.id
                        WHERE m.deleted_at IS NULL
                        GROUP BY mime_type
                        ORDER BY cnt DESC
                        LIMIT 50
                    ) img_fmt_sub
                ) AS image_format_distribution,

                /* 3) 视频编码分布 (codec) */
                (
                    SELECT COALESCE(jsonb_agg(jsonb_build_array(codec, cnt) ORDER BY cnt DESC), '[]'::jsonb)
                    FROM (
                        SELECT codec, COUNT(*) AS cnt
                        FROM videos
                        JOIN medias     m  ON m.content_id = videos.id
                        WHERE m.deleted_at IS NULL
                        GROUP BY codec
                        ORDER BY cnt DESC
                        LIMIT 50
                    ) v_codec_sub
                ) AS video_codec_distribution,

                /* 4) 视频格式分布 (mimetype) */
                (
                    SELECT COALESCE(jsonb_agg(jsonb_build_array(mime_type, cnt) ORDER BY cnt DESC), '[]'::jsonb)
                    FROM (
                        SELECT mime_type, COUNT(*) AS cnt
                        FROM videos
                        JOIN medias     m  ON m.content_id = videos.id
                        WHERE m.deleted_at IS NULL
                        GROUP BY mime_type
                        ORDER BY cnt DESC
                        LIMIT 50
                    ) v_fmt_sub
                ) AS video_format_distribution,

                /* 5) 视频 FPS 分布（向下取整到整数） */
                (
                    SELECT COALESCE(jsonb_agg(jsonb_build_array(fps, cnt) ORDER BY cnt DESC), '[]'::jsonb)
                    FROM (
                        SELECT FLOOR(frame_rate)::text AS fps, COUNT(*) AS cnt
                        FROM videos
                        JOIN medias     m  ON m.content_id = videos.id
                        WHERE m.deleted_at IS NULL
                        GROUP BY FLOOR(frame_rate)
                        ORDER BY cnt DESC
                    ) fps_sub
                ) AS video_fps_distribution,

                /* 6) 图片分辨率分布（枚举 resolution_level） */
                (
                    SELECT COALESCE(jsonb_agg(jsonb_build_array(resolution_level::text, cnt) ORDER BY cnt DESC), '[]'::jsonb)
                    FROM (
                        SELECT resolution_level, COUNT(*) AS cnt
                        FROM images
                        JOIN medias     m  ON m.content_id = images.id
                        WHERE m.deleted_at IS NULL
                        GROUP BY resolution_level
                        ORDER BY cnt DESC
                    ) img_res_sub
                ) AS image_resolution_distribution,

                /* 7) 视频分辨率分布（枚举 resolution_level） */
                (
                    SELECT COALESCE(jsonb_agg(jsonb_build_array(resolution_level::text, cnt) ORDER BY cnt DESC), '[]'::jsonb)
                    FROM (
                        SELECT resolution_level, COUNT(*) AS cnt
                        FROM videos
                        JOIN medias     m  ON m.content_id = videos.id
                        WHERE m.deleted_at IS NULL
                        GROUP BY resolution_level
                        ORDER BY cnt DESC
                    ) vid_res_sub
                ) AS video_resolution_distribution;
            """
        )
        rows = (await session.execute(text(sql))).mappings().all()

        return MediaStatDistributions(**rows[0])


@register_query_handler(MediaLibraryStatisticsQuery)
@dataclass
class MediaLibraryStatisticsQueryHandler(HandlerProtocol):
    unit_of_work_factory: UnitOfWorkFactory

    async def handle(self, event: MediaLibraryStatisticsQuery) -> MediaLibraryStatisticsResult:
        async with self.unit_of_work_factory.create() as uow:
            stmt = text(
                dedent(
                    """
                WITH base AS (
                    SELECT
                        m.id,
                        m.type,
                        m.created_at,
                        m.is_trashed,
                        m.is_favorite,
                        m.deleted_at,

                        /* 把 images / videos 的度量列直接拉进来，方便聚合 */
                        i.file_size                       AS image_size,
                        v.file_size                       AS video_size,

                        NOT EXISTS (
                            SELECT 1 FROM media_tags mt
                            WHERE mt.media_id = m.id
                        )                                 AS is_untagged
                    FROM medias  m
                    LEFT JOIN images i  ON m.content_id = i.id AND m.type = 'image'
                    LEFT JOIN videos v  ON m.content_id = v.id AND m.type = 'video'
                )
                SELECT
                    COUNT(*)                                   AS total_media_count,
                    COUNT(*) FILTER (WHERE type = 'image')     AS total_image_count,
                    COUNT(*) FILTER (WHERE type = 'video')     AS total_video_count,

                    COALESCE(SUM(image_size), 0)               AS total_image_size,
                    COALESCE(SUM(video_size), 0)               AS total_video_size,

                    COUNT(*) FILTER (WHERE is_untagged)                         AS untagged_media_count,

                    COUNT(*) FILTER (WHERE is_favorite AND type = 'image')     AS favorite_image_count,
                    COUNT(*) FILTER (WHERE is_favorite AND type = 'video')     AS favorite_video_count,

                    COUNT(*) FILTER (WHERE is_trashed )                         AS trash_count

                FROM base
                WHERE deleted_at IS NULL
                """
                )
            )
            result = (await uow.session.execute(stmt)).first()
            return MediaLibraryStatisticsResult(
                trash_count=result.trash_count,
                untagged_count=result.untagged_media_count,
                total_library_size=result.total_video_size + result.total_image_size,
                favorite_count=result.favorite_image_count + result.favorite_video_count,
                images=MediaCategoryStats(count=result.total_image_count, total_size=result.total_image_size),
                videos=MediaCategoryStats(count=result.total_video_count, total_size=result.total_video_size),
            )
