from google.protobuf import empty_pb2

from core import Dispatcher
from application.contracts.queries import ListGroupQuery
from interfaces.grpc.services.group_mappers import to_rpc_groups_response
from genproto.services import group_service_pb2_grpc
from genproto.services.group_service_pb2 import ListGroupRequest as RPCListGroupsRequest
from application.contracts.commands import (
    CreateGroupCommand,
    UpdateGroupProfileCommand,
    DeleteGroupsCommand, ClearGroupMembersCommand, SetGroupCoverMediaCommand, MergeGroupsCommand,
    AddMembersToGroupCommand, RemoveMembersFromGroupCommand,
    SortGroupMembersCommand, ReorderGroupsCommand, MoveGroupMemberCommand
)
from services import group_service_pb2


class GroupService(group_service_pb2_grpc.GroupServiceServicer):
    def __init__(self, command_dispatcher: Dispatcher, query_dispatcher: Dispatcher):
        self.query_dispatcher = query_dispatcher
        self.command_dispatcher = command_dispatcher

    async def ListGroup(self, request: RPCListGroupsRequest, context) -> group_service_pb2.ListGroupResponse:
        result = await self.query_dispatcher.dispatch(ListGroupQuery())
        return group_service_pb2.ListGroupResponse(group=to_rpc_groups_response(result))

    async def CreateGroup(self, request: group_service_pb2.CreateGroupCommand, context):
        command = CreateGroupCommand(name=request.title, description=request.description)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def UpdateGroup(self, request: group_service_pb2.UpdateGroupCommand, context):
        command = UpdateGroupProfileCommand(
            name=request.title,
            group_id=request.id,
            description=request.description if request.HasField("description") else None,
        )
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def DeleteGroups(self, request: group_service_pb2.DeleteGroupsCommand, context):
        command = DeleteGroupsCommand(group_ids=request.group_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def SetGroupCover(self, request: group_service_pb2.SetGroupCoverCommand, context):
        # 如果用户没传值就忽略, 传了 0 就表示删除
        cover_id = request.cover_id if request.HasField('cover_id') and request.cover_id != 0 else None,
        command = SetGroupCoverMediaCommand(group_id=request.group_id, cover_id=cover_id)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def MergeGroups(self, request: group_service_pb2.MergeGroupsCommand, context):
        command = MergeGroupsCommand(target_id=request.target_id, source_ids=request.source_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def AddMembersToGroup(self, request: group_service_pb2.AddMembersToGroupCommand, context):
        command = AddMembersToGroupCommand(group_id=request.group_id, media_ids=request.media_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def RemoveMembersFromGroup(self, request: group_service_pb2.RemoveMembersFromGroupCommand, context):
        command = RemoveMembersFromGroupCommand(group_id=request.group_id, media_ids=request.media_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def ClearGroupMembers(self, request: group_service_pb2.ClearGroupMembersCommand, context):
        command = ClearGroupMembersCommand(group_ids=request.group_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def MoveGroupMember(self, request: group_service_pb2.MoveGroupMemberCommand, context):
        command = MoveGroupMemberCommand(
            group_id=request.group_id,
            media_id=request.media_id,
            prev_id=request.prev_id if request.HasField("prev_id") else None,
            next_id=request.next_id if request.HasField("next_id") else None,
        )
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def ReorderGroups(self, request: group_service_pb2.ReorderGroupsCommand, context):
        command = ReorderGroupsCommand(ordered_ids=request.ordered_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()

    async def SortGroupMembers(self, request: group_service_pb2.SortGroupMembersCommand, context):
        command = SortGroupMembersCommand(group_id=request.group_id, ordered_ids=request.ordered_ids)
        await self.command_dispatcher.dispatch(command)
        return empty_pb2.Empty()
