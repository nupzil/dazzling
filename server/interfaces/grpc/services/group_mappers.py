from typing import List

from application.contracts.results import GroupStatsResult
from genproto.resources import group_pb2
from interfaces.grpc.services.media_mappers import fill_timestamp


def to_rpc_groups_response(items: List[GroupStatsResult]) -> List[group_pb2.Group]:
    result: List[group_pb2.Group] = []
    for item in items:
        msg = group_pb2.Group(
            id=item.id,
            name=item.name,
            position=item.position,
            description=item.description,
            cover_id=item.cover_id,
            cover_url=item.cover_url,
            media_count=item.image_count + item.video_count,
        )
        fill_timestamp(msg, "created_at", item.created_at)
        fill_timestamp(msg, "updated_at", item.updated_at)
        result.append(msg)
    return result
