from datetime import timedelta
from typing import Optional, List

from common.enums_pb2 import MediaType
from genproto.resources import media_pb2
from genproto.common import pagination_pb2, enums_pb2
from google.protobuf import timestamp_pb2, duration_pb2
from genproto.services import media_service_pb2_grpc, media_service_pb2

from core import Dispatcher
from application.contracts.common import Pager
from application.contracts.queries import MediaQuery
from application.contracts.results import MediaResult, ImageResult, VideoResult, MediaListResult


def to_media_type(value: enums_pb2.MediaType) -> Optional[MediaType]:
    match value:
        case enums_pb2.MEDIA_TYPE_UNSPECIFIED:
            return None
        case enums_pb2.MediaType.VIDEO:
            return MediaType.VIDEO
        case enums_pb2.MediaType.IMAGE:
            return MediaType.IMAGE
        case _:
            raise NotImplemented


def to_rpc_media_list_response(items: List[MediaResult]) -> List[media_pb2.Media]:
    result: List[media_pb2.Media] = []
    for item in items:
        if item.type == "image":
            image_media = item  # type: ImageResult
            result.append(
                media_pb2.Media(
                    id=item.id,
                    type=image_media.type,
                    description=image_media.description,
                    created_at=timestamp_pb2.Timestamp().FromDatetime(image_media.created_at),
                )
            )
        elif item.type == "video":
            video_media = item  # type: VideoResult
            result.append(
                media_pb2.Media(
                    id=item.id,
                    type=video_media.type,
                    created_at=video_media.created_at,
                    description=video_media.description,
                    video=media_pb2.Video(
                        duration=duration_pb2.Duration().FromTimedelta(timedelta(seconds=video_media.video.duration))
                    ),
                )
            )
        else:
            raise NotImplemented
    return result


class MediaService(media_service_pb2_grpc.MediaServiceServicer):
    def __init__(self, query_dispatcher: Dispatcher):
        self.query_dispatcher = query_dispatcher

    async def QueryList(self, request: media_service_pb2.MediaListRequest, context):
        response: MediaListResult = await self.query_dispatcher.dispatch(
            MediaQuery(
                tags=request.tag_ids,
                groups=request.group_ids,
                pager=Pager(page=request.page, page_size=request.page_size),
                type=[to_media_type(e) for e in request.types if e != enums_pb2.MediaType.MEDIA_TYPE_UNSPECIFIED],
            )
        )
        return media_service_pb2.MediaListResponse(
            items=to_rpc_media_list_response(response.items),
            pagination=pagination_pb2.Pagination(
                page=response.page,
                page_size=response.page_size,
                total_items=response.total_items,
            ),
        )
