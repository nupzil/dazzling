from pydantic import Field
from typing import List

from application.contracts.commands import MoveToTrashCommand, RestoreTrashItemsCommand
from application.contracts.commands.media import DeleteTrashItemsCommand
from interfaces.http.requests.base import BaseRequest


class MoveToTrashRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要移动到回收站的媒体 ID 列表")

    def into(self) -> MoveToTrashCommand:
        return MoveToTrashCommand(media_ids=self.media_ids)


class RestoreTrashItemsRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要从回收站还原的媒体 ID 列表")

    def into(self) -> RestoreTrashItemsCommand:
        return RestoreTrashItemsCommand(media_ids=self.media_ids)


class DeleteTrashItemsRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="需要清除的媒体 ID 列表")

    def into(self) -> DeleteTrashItemsCommand:
        return DeleteTrashItemsCommand(media_ids=self.media_ids)
