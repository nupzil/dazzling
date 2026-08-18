from typing import Optional, List

import shared.enums
from application.contracts.queries.media2 import MediaListScene, MediaListSortField, MediaFilter
from genproto.resources import media_pb2
from genproto.services import media_service_pb2
from genproto.common import enums_pb2, objects_pb2
from interfaces.grpc.shared import fill_timestamp, to_rpc_duration
from application.contracts.results import MediaResult, MediaCategoryStats, MediaLibraryStatisticsResult


def to_media_type(value: enums_pb2.MediaType) -> Optional[shared.enums.MediaType]:
    match value:
        case enums_pb2.MEDIA_TYPE_UNSPECIFIED:
            return None
        case enums_pb2.MediaType.VIDEO:
            return shared.enums.MediaType.VIDEO
        case enums_pb2.MediaType.IMAGE:
            return shared.enums.MediaType.IMAGE
        case _:
            raise NotImplemented


def to_rpc_resolution_level(value: shared.enums.ResolutionLevel) -> enums_pb2.ResolutionLevel:
    match value:
        case shared.enums.ResolutionLevel.HD:
            return enums_pb2.ResolutionLevel.HD
        case shared.enums.ResolutionLevel.SD:
            return enums_pb2.ResolutionLevel.SD
        case shared.enums.ResolutionLevel.FHD:
            return enums_pb2.ResolutionLevel.FHD
        case shared.enums.ResolutionLevel.QHD:
            return enums_pb2.ResolutionLevel.QHD
        case shared.enums.ResolutionLevel.UHD:
            return enums_pb2.ResolutionLevel.UHD
        case shared.enums.ResolutionLevel.EIGHT_K:
            return enums_pb2.ResolutionLevel.EIGHT_K
        case _:
            return enums_pb2.ResolutionLevel.RESOLUTION_UNSPECIFIED


def to_rpc_entity_ref_object(value: shared.object_values.EntityRef) -> objects_pb2.EntityRef:
    return objects_pb2.EntityRef(id=value.id, name=value.name)


def to_rpc_media_entity_time_attr(item: MediaResult, msg: media_pb2.Media) -> None:
    fill_timestamp(msg, "trashed_at", item.trashed_at)
    fill_timestamp(msg, "created_at", item.created_at)
    fill_timestamp(msg, "favorite_at", item.favorite_at)
    fill_timestamp(msg, "updated_at", item.updated_at)


def to_media_scene(item: media_service_pb2.TimelineRequest.Scene) -> MediaListScene:
    match item:
        case media_service_pb2.TimelineRequest.Scene.tag:
            return MediaListScene.TAG
        case media_service_pb2.TimelineRequest.Scene.group:
            return MediaListScene.GROUP
        case media_service_pb2.TimelineRequest.Scene.trash:
            return MediaListScene.TRASH
        case media_service_pb2.TimelineRequest.Scene.favorite:
            return MediaListScene.FAVORITE

        case _:
            return MediaListScene.UNSPECIFIED


def to_media_sort_field(sort_by: media_service_pb2.ListMediaRequest.SortField) -> MediaListSortField:
    match sort_by:
        case media_service_pb2.ListMediaRequest.SortField.created_at:
            return MediaListSortField.CREATED_AT
        case media_service_pb2.ListMediaRequest.SortField.file_size:
            return MediaListSortField.FILE_SIZE
        case media_service_pb2.ListMediaRequest.SortField.ranking:
            return MediaListSortField.RANKING
        case media_service_pb2.ListMediaRequest.SortField.occurred_at:
            return MediaListSortField.OCCURRED_AT
        case _:
            return MediaListSortField.UNSPECIFIED


def to_rpc_media_list_response(items: List[MediaResult]) -> List[media_pb2.Media]:
    result: List[media_pb2.Media] = []
    for item in items:
        if item.type == "image":
            image_info = media_pb2.Image(
                id=item.id,
                sha1=item.image.sha1,
                url=item.image.url,
                width=item.image.width,
                height=item.image.height,
                blur_hash=item.image.blur_hash,
                extension=item.image.extension,
                file_size=item.image.file_size,
                file_name=item.image.file_name,
                mime_type=item.image.mime_type,
                sharpness_score=item.image.sharpness_score,
                resolution=to_rpc_resolution_level(item.image.resolution)
            )

            msg = media_pb2.Media(
                id=item.id,
                type=enums_pb2.IMAGE,
                description=item.description,
                is_trashed=item.is_trashed,
                is_favorite=item.is_favorite,
                tags=[to_rpc_entity_ref_object(e) for e in item.tags],
                groups=[to_rpc_entity_ref_object(e) for e in item.groups],
                image=image_info
            )

            to_rpc_media_entity_time_attr(item=item, msg=msg)
            result.append(msg)
        elif item.type == "video":
            video_info = media_pb2.Video(
                id=item.id,
                sha1=item.video.sha1,
                url=item.video.url,
                width=item.video.width,
                height=item.video.height,
                duration=to_rpc_duration(seconds=int(item.video.duration)),
                blur_hash=item.video.blur_hash,
                extension=item.video.extension,
                file_size=item.video.file_size,
                file_name=item.video.file_name,
                mime_type=item.video.mime_type,
                cover_image=item.video.cover_image,
                bitrate=item.video.bitrate,
                frame_rate=item.video.frame_rate,
                frame_count=item.video.frame_count,
                codec=item.video.codec,
                format=item.video.format,
                sharpness_score=item.video.sharpness_score,
                resolution=to_rpc_resolution_level(item.video.resolution)
            )

            msg = media_pb2.Media(
                id=item.id,
                type=enums_pb2.VIDEO,
                is_trashed=item.is_trashed,
                is_favorite=item.is_favorite,
                tags=[to_rpc_entity_ref_object(e) for e in item.tags],
                groups=[to_rpc_entity_ref_object(e) for e in item.groups],
                description=item.description,
                video=video_info,
            )

            to_rpc_media_entity_time_attr(item=item, msg=msg)
            result.append(msg)
        else:
            raise NotImplemented
    return result


def to_list_media_filter(f: media_service_pb2.MediaFilter) -> MediaFilter:
    media_types = [to_media_type(e) for e in f.media_types if e != enums_pb2.MediaType.MEDIA_TYPE_UNSPECIFIED]
    return MediaFilter(
        media_types=media_types,
        tag_ids=f.tag_ids or [],
        group_ids=f.group_ids or [],
        keyword=f.keyword if f.HasField("keyword") else None,
        created_after=f.created_after if f.HasField("created_after") else None,
        created_before=f.created_before if f.HasField("created_after") else None,
        occurred_after=f.occurred_after if f.HasField("occurred_after") else None,
        occurred_before=f.occurred_before if f.HasField("occurred_before") else None,
    )


def to_rpc_media_statistics(item: MediaLibraryStatisticsResult) -> media_service_pb2.StatisticsResponse:
    return media_service_pb2.StatisticsResponse(
        images=media_service_pb2.StatisticsResponse.MediaStats(
            count=item.images.count,
            total_size=item.images.total_size
        ),
        videos=media_service_pb2.StatisticsResponse.MediaStats(
            count=item.videos.count,
            total_size=item.videos.total_size
        ),
        trash_count=item.trash_count,
        untagged_count=item.untagged_count,
        favorite_count=item.favorite_count,
        total_library_size=item.total_library_size,
    )
