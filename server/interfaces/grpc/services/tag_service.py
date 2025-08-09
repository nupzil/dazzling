from google.protobuf import empty_pb2
from genproto.services.tag_service_pb2 import (
    CreateTagCommand as RpcCreateTagCommand,
    UpdateTagCommand as RpcUpdateTagCommand,
    DeleteTagCommand as RpcDeleteTagCommand,
    MergeTagCommand as RpcMergeTagCommand,
    TagIdentifier as RpcTagIdentifier,
)
from genproto.services import tag_service_pb2_grpc
from application.contracts.commands import (
    CreateTagCommand,
    UpdateTagCommand,
    DeleteTagCommand,
    MergeTagCommand,
)
from core import Dispatcher
from domain.value_objects.tag_identifier import TagIdentifier


def to_tag_identifier(rpc_identifier: RpcTagIdentifier) -> TagIdentifier:
    return TagIdentifier(
        id=rpc_identifier.id if rpc_identifier.HasField("id") else None,
        name=rpc_identifier.name if rpc_identifier.HasField("name") else None,
    )


class TagService(tag_service_pb2_grpc.TagServiceServicer):
    def __init__(self, command_dispatcher: Dispatcher):
        self.command_dispatcher = command_dispatcher

    async def CreateTag(self, request: RpcCreateTagCommand, context):
        command = CreateTagCommand(name=request.name)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def UpdateTag(self, request: RpcUpdateTagCommand, context):
        command = UpdateTagCommand(
            tag_identifier=to_tag_identifier(request.tag_identifier),
            name=request.name,
        )
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def DeleteTag(self, request: RpcDeleteTagCommand, context):
        command = DeleteTagCommand(
            tag_identifier=to_tag_identifier(request.tag_identifier),
        )
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def MergeTag(self, request: RpcMergeTagCommand, context):
        command = MergeTagCommand(
            target_tag_identifier=to_tag_identifier(request.target_tag_identifier),
            source_tag_ids=list(request.source_tag_ids),
        )
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()
