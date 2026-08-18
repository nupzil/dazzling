from typing import List
from pydantic import Field

from interfaces.http.requests.base import BaseRequest
from application.contracts.commands import MergeTagsCommand, CreateTagCommand, UpdateTagCommand


class CreateTagRequest(BaseRequest):
    tag_name: str = Field(..., description="标签名称")

    def into(self) -> CreateTagCommand:
        return CreateTagCommand(name=self.tag_name)


class UpdateTagRequest(BaseRequest):
    tag_name: str = Field(..., description="标签名称")

    def into(self, tag_id: int) -> UpdateTagCommand:
        return UpdateTagCommand(name=self.tag_name, tag_id=tag_id)


class MergeTagsRequest(BaseRequest):
    target_tag_id: str = Field(..., description="目标标签 ID，合并后的标签")
    source_tag_ids: List[str] = Field(..., description="要合并的源标签 ID 列表")

    def into(self) -> MergeTagsCommand:
        return MergeTagsCommand(target_tag_id=self.target_tag_id, source_tag_ids=self.source_tag_ids)



