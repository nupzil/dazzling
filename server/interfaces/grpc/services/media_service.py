from application.contracts.queries.media2 import ListMediaRequest, MediaFilter, TimelineRequest
from core import Dispatcher
from google.protobuf import empty_pb2
from application.contracts.results.media import CursorMediaListResult, TimelineResult
from genproto.services import media_service_pb2_grpc, media_service_pb2
from application.contracts.queries import MediaLibraryStatisticsQuery
from interfaces.grpc.services.media_mappers import (
    to_rpc_media_list_response, to_rpc_media_statistics, to_media_scene,
    to_media_type, to_media_sort_field, to_list_media_filter,
)
from genproto.services.media_service_pb2 import (
    ListMediaRequest as RPCListMediaRequest,
    TimelineRequest as RPCGetTimelineRequest,
    TimelineResponse as RPCTimelineResponse,
)
from application.contracts.commands import (
    UpdateMediaBasicInfoCommand,
    EmptyTrashCommand,
    DetachTagsFromMediaCommand,
    FavoriteMediaCommand,
    ArchiveMediaCommand,
    SetMediaTagsCommand,
    RestoreMediaCommand,
    UnfavoriteMediaCommand,
    MarkDeletedCommand,
    RestoreAllMediaInTrashCommand,
    RemoveMediaFromGroupsCommand,
    SetMediaGroupsCommand,
    AttachTagsToMediaCommand,
    AddMediaToGroupsCommand,
    MoveMediaBetweenGroupsCommand,
    MoveMediaBetweenTagsCommand,
)


class MediaService(media_service_pb2_grpc.MediaServiceServicer):
    def __init__(self, query_dispatcher: Dispatcher, command_dispatcher: Dispatcher):
        self.query_dispatcher = query_dispatcher
        self.command_dispatcher = command_dispatcher

    async def ListMedia(self, request: RPCListMediaRequest, context) -> media_service_pb2.ListMediaResponse:
        response: CursorMediaListResult = await self.query_dispatcher.dispatch(
            ListMediaRequest(
                scene=to_media_scene(request.scene),
                filter=to_list_media_filter(request.filter),
                sort_by=to_media_sort_field(request.sort_by),
                is_desc=request.is_desc if request.HasField("is_desc") else None,
                page_size=request.page_size if request.HasField("page_size") else 20,
                page_token=request.page_token if request.HasField("page_token") else None,
            )
        )
        return media_service_pb2.ListMediaResponse(
            total=response.total,
            next_token=response.next_cursor,
            media=to_rpc_media_list_response(response.items),
        )

    async def TimeLine(self, request: RPCGetTimelineRequest, context) -> RPCTimelineResponse:
        result = await self.query_dispatcher.dispatch(
            TimelineRequest(
                scene=to_media_scene(request.scene),
                filter=to_list_media_filter(request.filter),
                precision="DAY" if request.precision != RPCGetTimelineRequest.Precision.MONTH else "MONTH",
            )
        )
        response = []
        for item in result:  # type:TimelineResult
            response.append(media_service_pb2.TimelineResponse.TimeBucket(
                start_timestamp=item.start_timestamp,
                end_timestamp=item.end_timestamp,
                date_str=item.date_str,
                count=item.count,
            ))
        return media_service_pb2.TimelineResponse(buckets=response)

    async def Statistics(self, request, context) -> media_service_pb2.StatisticsResponse:
        query = MediaLibraryStatisticsQuery()
        result = await self.query_dispatcher.dispatch(query)
        return to_rpc_media_statistics(result)

    async def UpdateMedia(self, request: media_service_pb2.UpdateMediaCommand, context):
        command = UpdateMediaBasicInfoCommand(media_id=request.id, description=request.description)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def TrashMedia(self, request: media_service_pb2.TrashMediaCommand, context):
        command = ArchiveMediaCommand(media_ids=request.media_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def RestoreMedia(self, request: media_service_pb2.RestoreMediaCommand, context):
        command = RestoreMediaCommand(media_ids=request.media_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def RestoreAllMedia(self, request: media_service_pb2.RestoreAllMediaCommand, context):
        command = RestoreAllMediaInTrashCommand()
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def PurgeMedia(self, request: media_service_pb2.PurgeMediaCommand, context):
        command = MarkDeletedCommand(media_ids=request.media_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def EmptyTrash(self, request: media_service_pb2.EmptyTrashCommand, context):
        command = EmptyTrashCommand()
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def FavoriteMedia(self, request: media_service_pb2.FavoriteMediaCommand, context):
        command = FavoriteMediaCommand(media_ids=request.media_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def UnfavoriteMedia(self, request: media_service_pb2.UnfavoriteMediaCommand, context):
        command = UnfavoriteMediaCommand(media_ids=request.media_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def SetMediaTags(self, request: media_service_pb2.SetMediaTagsCommand, context):
        command = SetMediaTagsCommand(media_id=request.media_id, tag_ids=request.tag_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def SetMediaGroups(self, request: media_service_pb2.SetMediaGroupsCommand, context):
        command = SetMediaGroupsCommand(media_id=request.media_id, group_ids=request.group_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def AttachTagsToMedia(self, request: media_service_pb2.AttachTagsToMediaCommand, context):
        command = AttachTagsToMediaCommand(media_ids=request.media_ids, tag_ids=request.tag_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def DetachTagsFromMedia(self, request: media_service_pb2.DetachTagsFromMediaCommand, context):
        command = DetachTagsFromMediaCommand(media_ids=request.media_ids, tag_ids=request.tag_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def AddMediaToGroups(self, request: media_service_pb2.AddMediaToGroupsCommand, context):
        command = AddMediaToGroupsCommand(media_ids=request.media_ids, group_ids=request.group_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def RemoveMediaFromGroups(self, request: media_service_pb2.RemoveMediaFromGroupsCommand, context):
        command = RemoveMediaFromGroupsCommand(media_ids=request.media_ids, group_ids=request.group_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def MoveMediaBetweenTags(self, request: media_service_pb2.MoveMediaBetweenTagsCommand, context):
        command = MoveMediaBetweenTagsCommand(
            media_ids=request.media_ids,
            to_tag_ids=request.to_tag_ids,
            from_tag_id=request.from_tag_id,
        )
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def MoveMediaBetweenGroups(self, request: media_service_pb2.MoveMediaBetweenGroupsCommand, context):
        command = MoveMediaBetweenGroupsCommand(
            media_ids=request.media_ids,
            to_group_ids=request.to_group_ids,
            from_group_id=request.from_group_id,
        )
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()
