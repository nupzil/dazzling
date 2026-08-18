import base64
import json
import datetime
from typing import Any, List, Optional, Tuple


class CursorField:
    # 增加对 NoneType 的映射支持
    TYPE_MAP = {
        datetime.datetime: "dt",
        int: "i",
        float: "f",
        str: "s",
        type(None): "n"  # 专门处理 NULL
    }

    def __init__(self, name: str, value: Any):
        self.name = name
        self.value = value
        # 如果 value 是 None，type_code 会变成 "n"
        self.type_code = self.TYPE_MAP.get(type(value), "s")

    def to_dict(self) -> dict:
        val = self.value
        # 只有在 datetime 且不为 None 时才转换格式
        if isinstance(val, datetime.datetime):
            val = val.isoformat()
        return {"n": self.name, "v": val, "t": self.type_code}

    @classmethod
    def from_dict(cls, data: dict) -> 'CursorField':
        name = data["n"]
        val = data["v"]
        t = data["t"]

        # 核心逻辑：如果是 "n" 标识符，直接返回 None，跳过所有解析
        if t == "n" or val is None:
            return cls(name, None)

        if t == "dt":
            dt = datetime.datetime.fromisoformat(val)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=datetime.timezone.utc)
            val = dt
        elif t == "i":
            val = int(val)
        elif t == "f":
            val = float(val)
        # "s" 默认就是字符串，保持 val 不变

        return cls(name, val)


# CursorSerializer 逻辑保持不变...
class CursorSerializer:
    """负责游标令牌的生成与解析"""

    @staticmethod
    def encode(fields: List[CursorField]) -> str:
        """将多个字段序列化为 Base64 Token"""
        if not fields:
            return ""

        payload = [f.to_dict() for f in fields]
        json_str = json.dumps(payload, separators=(',', ':'))  # 压缩 JSON 体积
        return base64.urlsafe_b64encode(json_str.encode("utf-8")).decode("utf-8")

    @staticmethod
    def decode(token: str) -> List[CursorField]:
        """将 Base64 Token 还原为 Field 对象列表"""
        if not token:
            return []
        try:
            # 使用 urlsafe_b64 以便在 URL 中直接传输
            decoded_str = base64.urlsafe_b64decode(token).decode("utf-8")
            data_list = json.loads(decoded_str)
            return [CursorField.from_dict(d) for d in data_list]
        except Exception:
            return []
