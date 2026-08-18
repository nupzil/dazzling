from typing import List

from application.contracts.results import TagStatsResult
from genproto.resources import tag_pb2
from interfaces.grpc.shared import fill_timestamp


def to_rpc_tags_response(items: List[TagStatsResult]) -> List[tag_pb2.Tag]:
    result: List[tag_pb2.Tag] = []
    for item in items:
        msg = tag_pb2.Tag(
            id=item.id,
            name=item.name,
            media_count=item.image_count + item.video_count,
        )
        fill_timestamp(msg, "created_at", item.created_at)
        result.append(msg)
    return result
