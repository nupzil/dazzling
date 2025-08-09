import re
from typing import Optional
from datetime import datetime
from dataclasses import dataclass

from shared.exceptions import InvalidDataError

TAG_PATTERN = re.compile(r"^[a-zA-Z0-9\u4e00-\u9fff][\w\u4e00-\u9fff\-]{0,31}$")


@dataclass
class TagEntity:
    name: str
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    def __post_init__(self):
        self.name = self.normalize_and_validate_name(self.name)

    def rename(self, *, new_name: str) -> None:
        self.name = self.normalize_and_validate_name(new_name)

    @classmethod
    def normalize_and_validate_name(cls, raw_tag_name: str) -> str:
        if not isinstance(raw_tag_name, str):
            raise InvalidDataError("标签名必须是字符串类型。")

        normalized_name = raw_tag_name.strip()

        if not normalized_name:
            raise InvalidDataError("标签名不能为空或仅包含空格。")

        if not TAG_PATTERN.fullmatch(normalized_name):
            if len(normalized_name) > 32:
                raise InvalidDataError("标签名长度不能超过32个字符。")
            elif not re.match(r"^[a-zA-Z0-9\u4e00-\u9fff]", normalized_name):
                raise InvalidDataError("标签名必须以字母、数字或中文开头。")
            else:
                # Catch-all for other pattern mismatches
                raise InvalidDataError(
                    "标签名包含非法字符或不符合命名规则（支持字母、数字、中文、连字符，且不能以连字符结尾）。"
                )

        return normalized_name
