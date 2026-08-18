from typing import Optional, List
from pydantic import BaseModel, Field


class CreateTagCommand(BaseModel):
    name: str = Field(..., description="标签名字")


class UpdateTagCommand(BaseModel):
    tag_id: int = Field(..., description="标签ID")
    name: str = Field(..., description="标签名称")


class DeleteTagsCommand(BaseModel):
    tag_ids: List[int] = Field(..., description="标签ID")


class MergeTagsCommand(BaseModel):
    target_tag_id: int = Field(..., description="目标标签 ID，合并后的标签")
    source_tag_ids: List[int] = Field(..., description="要合并的源标签 ID 列表")


