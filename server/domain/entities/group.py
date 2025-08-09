import re
from datetime import datetime
from typing import Optional
from dataclasses import dataclass

from shared.exceptions import InvalidDataError

GROUP_PATTERN = re.compile(r"^[a-zA-Z0-9\u4e00-\u9fff][\w\u4e00-\u9fff \-]{0,63}$")


@dataclass
class GroupEntity:
    name: str
    position: int
    description: str
    id: Optional[int] = None
    cover_id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __post_init__(self):
        self.name = self.normalize_and_validate_name(self.name)
        self.description = self.normalize_and_validate_description(self.description)

    def update(self, *, name: Optional[str] = None, description: Optional[str] = None, cover_id: Optional[int] = None):
        if name is not None:
            self.name = GroupEntity.normalize_and_validate_name(name)

        if description is not None:
            self.description = self.normalize_and_validate_description(description)

        if cover_id is not None:
            self.cover_id = cover_id

    def rename(self, *, new_name: str) -> None:
        self.name = GroupEntity.normalize_and_validate_name(new_name)

    @classmethod
    def normalize_and_validate_name(cls, raw_name: str) -> str:
        if not isinstance(raw_name, str):
            raise InvalidDataError("分组名必须是字符串类型。")

        normalized_name = raw_name.strip()

        if not normalized_name:
            raise InvalidDataError("分组名不能为空或仅包含空格。")

        if not bool(GROUP_PATTERN.fullmatch(normalized_name)):
            if len(normalized_name) > 64:
                raise InvalidDataError("分组名长度不能超过64个字符。")
            elif not re.match(r"^[a-zA-Z0-9\u4e00-\u9fff]", normalized_name):
                raise InvalidDataError("分组名必须以字母、数字或中文开头。")
            else:
                raise InvalidDataError(
                    "分组名包含非法字符或不符合命名规则（支持字母、数字、中文、空格、连字符，且不能以连字符结尾）。"
                )
        return normalized_name

    @classmethod
    def normalize_and_validate_description(cls, raw_description: str) -> str:
        if not isinstance(raw_description, str):
            raise InvalidDataError("分组描述必须是字符串类型。")

        normalized_description = raw_description.strip()

        if len(normalized_description) > 512:
            raise InvalidDataError("分组描述长度不能超过512个字符。")

        return normalized_description
