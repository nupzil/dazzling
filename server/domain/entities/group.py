from datetime import datetime
from typing import Optional, List
from dataclasses import dataclass, field

from domain.entities.base import BaseEntity
from domain.value_objects import GroupMember
from shared.exceptions import ReorderCollisionError


# todo 感觉可以直接维护一个 count 字段, 在 Entity 中处理就行, 目前相关操作都经过了 Entity, 或者通过领域事件处理也行


def _calculate_midpoint(prev_pos: Optional[int], next_pos: Optional[int]) -> int:
    """中值增量位置计算"""
    # 场景 1: 移到最顶端
    if prev_pos is None and next_pos is not None:
        new_pos = next_pos // 2
    # 场景 2: 移到最底端
    elif next_pos is None and prev_pos is not None:
        new_pos = prev_pos + GroupEntity.POSITION_STEP
    # 场景 3: 移到两者之间
    elif prev_pos is not None and next_pos is not None:
        new_pos = (prev_pos + next_pos) // 2
    else:
        new_pos = GroupEntity.POSITION_STEP  # 兜底逻辑

    # 检查空间是否耗尽 (碰撞检查)
    if new_pos == prev_pos or new_pos == next_pos:
        raise ReorderCollisionError("排序空间已耗尽，需要触发重平衡")

    return new_pos


def _calculate_reorder_positions(ordered_ids: List[int]) -> dict[int, int]:
    """全量排序权重生成"""
    return {gid: (i + 1) * GroupEntity.POSITION_STEP for i, gid in enumerate(ordered_ids)}


def _normalize_and_validate_name(name: str) -> str:
    if not isinstance(name, str):
        raise ValueError("分组名称必须是字符串")

    # 1. 基础清洗：去除首尾空格，并合并中间多余的空白符
    normalized = " ".join(name.split())

    # 2. 规则校验
    length = len(normalized)
    if length < 1:
        raise ValueError("分组名称不能为空")
    if length > 64:
        raise ValueError("分组名称长度不能超过64个字符")

    # 3. 字符合法性（可选：如果你想限制非法字符）
    # 这里建议只禁止掉对存储和渲染有危害的控制字符
    if any(ord(c) < 32 for c in normalized):
        raise ValueError("分组名称包含非法控制字符")

    return normalized


def _normalize_description(desc: str) -> str:
    return desc.strip()[:500] if desc else ""


@dataclass
class GroupEntity(BaseEntity):
    name: str
    position: int
    description: str = ""
    id: Optional[int] = None
    is_cover_manual: bool = False
    cover_id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    # 必须这些字段与数据库模型的相同, 这样方便**映射
    __track_fields__ = ["name", "position", "cover_id", "description", "is_cover_manual"]

    POSITION_STEP = 65535

    # 是否执行了全量清空
    _is_cleared_all: bool = field(default=False, repr=False)
    # 成员管理（私有）
    _members: Optional[list[GroupMember]] = field(default=None, repr=False)

    # 变更追踪器
    added_members: list[GroupMember] = field(default_factory=list)
    removed_member_ids: list[int] = field(default_factory=list)
    updated_members: list[GroupMember] = field(default_factory=list)

    def __post_init__(self):
        self.name = _normalize_and_validate_name(self.name)
        self.description = _normalize_description(self.description)
        super().__post_init__()

    @property
    def should_clear_all_members(self) -> bool:
        return self._is_cleared_all

    def set_cover(self, media_id: Optional[int]):
        self._ensure_members_loaded()
        if not media_id or media_id == 0:
            self.cover_id = None
            self.is_cover_manual = False
            self._auto_update_cover()
            return
        if not any(m.media_id == media_id for m in self._members):
            raise ValueError("封面媒体必须属于该分组")
        self.cover_id = media_id
        self.is_cover_manual = True

    def update_profile(self, *, name: Optional[str], description: Optional[str]):
        """更新分组基本信息"""
        if name is not None:
            self.name = _normalize_and_validate_name(name)
        if description is not None:
            self.description = _normalize_description(description)

    def reorder_members(self, ordered_ids: List[int]):
        self._ensure_members_loaded()
        current_ids = {m.media_id for m in self._members}
        if set(ordered_ids) != current_ids:
            raise ValueError("排序列表必须包含且仅包含分组内的所有成员")

        id_to_member = {m.media_id: m for m in self._members}
        new_ordered_members = []

        for i, m_id in enumerate(ordered_ids):
            member = id_to_member[m_id]
            new_pos = (i + 1) * GroupEntity.POSITION_STEP
            if member.position != new_pos:
                member.position = new_pos
                self.updated_members.append(member)
            new_ordered_members.append(member)

        self._members = new_ordered_members

    def move_member(self, media_id: int, prev_id: Optional[int], next_id: Optional[int]):
        self._ensure_members_loaded()
        # 找到对应成员
        target = self._find_member(media_id)
        prev_member = self._find_member(prev_id) if prev_id else None
        next_member = self._find_member(next_id) if next_id else None

        # 提取他们的 position
        prev_pos = prev_member.position if prev_member else None
        next_pos = next_member.position if next_member else None
        try:
            # 尝试计算新的位置
            new_pos = _calculate_midpoint(prev_pos, next_pos)
            # 更新该成员
            if target.position != new_pos:
                target.position = new_pos
                if target not in self.updated_members:
                    self.updated_members.append(target)
                # 其实内存中的顺序不是特别重要? 因为全量排序也用不到
                # self._members.sort(key=lambda x: x.position)
        except ReorderCollisionError:
            # 3. 核心：如果空间耗尽，自动触发内部重平衡
            # 这种“自愈”能力保证了业务的连续性，外部 Handler 甚至不需要知道发生了碰撞
            self._do_rebalance_all()
            # 重新尝试操作
            self.move_member(media_id=media_id, prev_id=prev_id, next_id=next_id)

    def sync_members(self, member_ids: list[GroupMember]):
        self._members = sorted(member_ids, key=lambda x: x.position)
        self._clear_collection_changes()

    def add_members(self, media_ids: list[int]):
        self._ensure_members_loaded()
        target_ids = set(media_ids)
        existing_ids = {m.media_id for m in self._members}
        new_media_ids = [m_id for m_id in target_ids if m_id not in existing_ids]
        if not new_media_ids:
            return
        current_max = self._members[-1].position if self._members else 0
        for i, m_id in enumerate(target_ids):
            new_pos = current_max + (i + 1) * GroupEntity.POSITION_STEP
            new_member = GroupMember(media_id=m_id, position=new_pos)
            self._members.append(new_member)
            self.added_members.append(new_member)
        self._auto_update_cover()

    def remove_members(self, media_ids: List[int]):
        self._ensure_members_loaded()
        target_ids = set(media_ids)
        # 记录真正被删除的 ID
        actual_removed = [m.media_id for m in self._members if m.media_id in target_ids]
        self.removed_member_ids.extend(actual_removed)
        self._members = [m for m in self._members if m.media_id not in target_ids]
        if self.cover_id in target_ids:
            self.cover_id = None
            self.is_cover_manual = False
            self._auto_update_cover()

    def clear_members(self):
        # 这里不要求加载 members, repo 调用单独的 clear 方法就好了
        self.cover_id = None
        self.is_cover_manual = False
        self._is_cleared_all = True
        self._members = []
        self.added_members = []
        self.updated_members = []
        self.removed_member_ids = []

    # 当媒体被移入回收站需要处理
    def on_media_trashed(self, media_ids: list[int]):
        if self.cover_id not in media_ids:
            return
        # 0 表示清除手动设置的封面, 改为使用默认封面
        self.set_cover(0)
        # 修改 position 还需要加载 members 先不改试试
        # member = self._find_member(media_id)
        # if not member:
        #     return
        # member.position = -1
        # self.updated_members.append(member)

    # 当媒体从回收站还原时需要处理
    @staticmethod
    def calculate_restore_positions(group_id: int, media_ids: list[int], current_max_pos: int) -> list[dict]:
        update_data = []
        sorted_ids = sorted(media_ids)
        for i, m_id in enumerate(sorted_ids):
            new_pos = current_max_pos + (i + 1) * GroupEntity.POSITION_STEP
            update_data.append({
                "media_id": m_id,
                "position": new_pos,
                "group_id": group_id,
            })
        return update_data

    def _auto_update_cover(self):
        if self.is_cover_manual:
            return
        if not self._members:
            self.cover_id = None
        else:
            # 业务规则：最新添加的作为封面（最后一个元素）
            self.cover_id = self._members[-1].media_id

    # 这个操作类似重置的, 一般只在数据库同步数据后被间接调用
    def _clear_collection_changes(self):
        self.added_members.clear()
        self.removed_member_ids.clear()
        self.updated_members.clear()
        self._is_cleared_all = False

    def _ensure_members_loaded(self):
        """内部断言：涉及成员操作前必须已加载"""
        if self._members is None:
            raise RuntimeError(f"Group {self.id} members not loaded. Call repo to load them first.")

    @classmethod
    def create(cls, name: str, position: int, description: str = "") -> "GroupEntity":
        """工厂方法：新建分组时，成员列表初始化为空列表而非 None"""
        # position 应该查询数据库计算出来再设置
        return cls(
            name=_normalize_and_validate_name(name),
            description=_normalize_description(description),
            position=position,
        )

    def _do_rebalance_all(self):
        """内部全量重平衡逻辑"""
        # 1. 先按现有 position 排序（保证相对顺序不变）
        self._members.sort(key=lambda x: x.position)

        # 2. 重新分配干净的步长
        for i, member in enumerate(self._members):
            new_pos = (i + 1) * GroupEntity.POSITION_STEP
            if member.position != new_pos:
                member.position = new_pos
                self.updated_members.append(member)

    def _find_member(self, media_id: int) -> GroupMember:
        for m in self._members:
            if m.media_id == media_id:
                return m
        raise ValueError(f"Member {media_id} not found in group")
