from application.contracts.queries.media2 import ColdDiscoveryQuery, GlobalRandomMediaQuery, HotTopMediaQuery
from common import enums_pb2
from core import Dispatcher
from genproto.services import media_analytics_service_pb2_grpc, media_analytics_service_pb2 as pb2
from interfaces.grpc.services.media_mappers import (
    to_rpc_media_list_response, to_media_type
)


class MediaAnalyticsService(media_analytics_service_pb2_grpc.MediaAnalyticsServiceServicer):
    def __init__(self, query_dispatcher: Dispatcher, command_dispatcher: Dispatcher):
        self.query_dispatcher = query_dispatcher
        self.command_dispatcher = command_dispatcher

    async def Discover(self, request: pb2.DiscoverRequest, context) -> pb2.DiscoverResponse:
        response = await self.query_dispatcher.dispatch(
            ColdDiscoveryQuery(
                limit=request.limit if request.HasField("limit") else 20,
            )
        )
        return pb2.DiscoverResponse(media=to_rpc_media_list_response(response))

    async def ShuffleAll(self, request: pb2.ShuffleRequest, context) -> pb2.DiscoverResponse:
        media_types = [to_media_type(e) for e in request.media_types if e != enums_pb2.MediaType.MEDIA_TYPE_UNSPECIFIED]
        response = await self.query_dispatcher.dispatch(
            GlobalRandomMediaQuery(
                limit=request.limit if request.HasField("limit") else 20,
                media_types=media_types
            )
        )
        return pb2.DiscoverResponse(media=to_rpc_media_list_response(response))

    async def Trending(self, request: pb2.TrendingRequest, context) -> pb2.DiscoverResponse:
        media_types = [to_media_type(e) for e in request.media_types if e != enums_pb2.MediaType.MEDIA_TYPE_UNSPECIFIED]
        response = await self.query_dispatcher.dispatch(
            HotTopMediaQuery(
                limit=request.limit if request.HasField("limit") else 20,
                media_types=media_types
            )
        )
        return pb2.DiscoverResponse(media=to_rpc_media_list_response(response))
