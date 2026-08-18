from google.protobuf import empty_pb2
from genproto.services.tag_service_pb2 import (
    CreateTagCommand as RpcCreateTagCommand,
    UpdateTagCommand as RpcUpdateTagCommand,
    DeleteTagsCommand as RpcDeleteTagCommand,
    MergeTagsCommand as RpcMergeTagsCommand,
    ListTagRequest as RpcListTagRequest,
    ListTagResponse as RpcListTagResponse,
)
from genproto.services import tag_service_pb2_grpc
from application.contracts.commands import (
  CreateTagCommand,
  UpdateTagCommand,
  DeleteTagsCommand,
  MergeTagsCommand,
)
from application.contracts.queries import ListTagQuery
from interfaces.grpc.services.tag_mappers import to_rpc_tags_response
from core import Dispatcher


class TagService(tag_service_pb2_grpc.TagServiceServicer):
    def __init__(self, command_dispatcher: Dispatcher, query_dispatcher: Dispatcher):
        self.query_dispatcher = query_dispatcher
        self.command_dispatcher = command_dispatcher

    async def ListTag(self, request: RpcListTagRequest, context) -> RpcListTagResponse:
        result = await self.query_dispatcher.dispatch(ListTagQuery())
        return RpcListTagResponse(tag=to_rpc_tags_response(result))

    async def CreateTag(self, request: RpcCreateTagCommand, context):
        command = CreateTagCommand(name=request.name)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def UpdateTag(self, request: RpcUpdateTagCommand, context):
        command = UpdateTagCommand(tag_id=request.id, name=request.name)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def DeleteTags(self, request: RpcDeleteTagCommand, context):
        command = DeleteTagsCommand(tag_ids=request.tag_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def MergeTags(self, request: RpcMergeTagsCommand, context):
        command = MergeTagsCommand(target_tag_id=request.target_id, source_tag_ids=request.source_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()
