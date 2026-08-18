import re
from typing import Optional
from datetime import datetime
from dataclasses import dataclass, field

from domain.entities.base import BaseEntity
from shared.exceptions import InvalidDataError

# 规则：字母或中文开头，中英数下划线连字符组成，不能空格
# 支持单字（中文/字母），不支持纯数字标签（可选）
TAG_STRICT_PATTERN = re.compile(
    r"^[a-zA-Z\u4e00-\u9fff][\w\u4e00-\u9fff\-]{0,30}[a-zA-Z0-9\u4e00-\u9fff]$|^[a-zA-Z\u4e00-\u9fff]$"
)


@dataclass
class TagEntity(BaseEntity):
    name: str
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    __track_fields__ = ["name"]

    def __post_init__(self):
        self.name = self._normalize_and_validate(self.name)
        super().__post_init__()

    def rename(self, *, new_name: str) -> None:
        cleaned_name = self._normalize_and_validate(new_name)
        if cleaned_name != self.name:
            self.name = cleaned_name

    @classmethod
    def create(cls, name: str) -> "TagEntity":
        return cls(name=name)

    @classmethod
    def _normalize_and_validate(cls, raw_name: str) -> str:
        if not isinstance(raw_name, str):
            raise InvalidDataError("标签名必须是字符串类型。")

        normalized = "".join(raw_name.split()).lower()

        if not normalized:
            raise InvalidDataError("标签名不能为空")
        if len(normalized) > 32:
            raise InvalidDataError("标签名长度不能超过32个字符")

        if not TAG_STRICT_PATTERN.fullmatch(normalized):
            if re.match(r"^[0-9]", normalized):
                raise InvalidDataError("标签名不能以数字开头")
            if not re.match(r"^[a-zA-Z\u4e00-\u9fff]", normalized):
                raise InvalidDataError("标签名必须以字母或中文开头")
            if not re.match(r".*[a-zA-Z0-9\u4e00-\u9fff]$", normalized):
                raise InvalidDataError("标签名不能以特殊符号结尾")
            raise InvalidDataError("标签名包含非法字符（仅支持中英文、数字、下划线、连字符）")

        return normalized
