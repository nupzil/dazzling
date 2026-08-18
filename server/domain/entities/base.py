from copy import deepcopy
from datetime import datetime
from typing import Any


class BaseEntity:
    __track_fields__: set[str] = set()

    def __post_init__(self):
        self._take_snapshot()

    def _collect_fields(self) -> dict[str, Any]:
        if not self.__track_fields__:
            return {}
        return {
            k: getattr(self, k)
            for k in self.__track_fields__
            if hasattr(self, k)
        }

    def _take_snapshot(self):
        self._initial_state = deepcopy(self._collect_fields())

    def mark_persisted(self):
        self._take_snapshot()
        if hasattr(self, '_clear_collection_changes'):
            self._clear_collection_changes()

    @property
    def is_dirty(self) -> bool:
        current_state = self._collect_fields()
        if current_state == self._initial_state:
            return False
        for key, value in current_state.items():
            initial_value = self._initial_state.get(key)
            if self._is_value_changed(value, initial_value):
                return True
        return False

    def get_dirty_fields(self) -> dict[str, Any]:
        current = self._collect_fields()
        dirty = {}
        for k, v in current.items():
            initial_v = self._initial_state.get(k)
            if self._is_value_changed(v, initial_v):
                dirty[k] = v
        return dirty

    @classmethod
    def _is_value_changed(cls, current_val: Any, initial_val: Any) -> bool:
        if isinstance(current_val, datetime) and isinstance(initial_val, datetime):
            # 排除微秒差异（兼容不支持微秒的数据库）
            # 排除时区差异（统一转为 offset-naive 进行绝对数值比较，或统一转 UTC）
            v1 = initial_val.replace(microsecond=0, tzinfo=None)
            v2 = current_val.replace(microsecond=0, tzinfo=None)
            return v1 != v2

        return current_val != initial_val
