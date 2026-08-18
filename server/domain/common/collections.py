from dataclasses import dataclass, field
from typing import Set, Generic, TypeVar, Optional, Iterable, FrozenSet

T = TypeVar("T")


@dataclass
class TrackedSet(Generic[T]):
    def __init__(self, initial_items: Optional[Iterable[T]] = None):
        self._initial: Set[T] = set(initial_items) if initial_items else set()
        self._current: Set[T] = set(self._initial)
        self._loaded: bool = initial_items is not None

    def __iter__(self):
        return iter(self.items)

    def __len__(self):
        return len(self.items)

    def __contains__(self, item):
        return item in self.items

    @property
    def items(self) -> frozenset[T]:
        if not self._loaded:
            raise RuntimeError("Data not loaded from repository")
        return frozenset(self._current)

    def add(self, item: T) -> bool:
        if item in self._current:
            return False
        self._current.add(item)
        return True

    def remove(self, item: T) -> bool:
        if item not in self._current:
            return False
        self._current.discard(item)
        return True

    def add_many(self, items: Iterable[T]) -> bool:
        changed = False
        for i in items:
            if self.add(i):
                changed = True
        return changed

    def remove_many(self, items: Iterable[T]) -> bool:
        changed = False
        for i in items:
            if self.remove(i):
                changed = True
        return changed

    def replace(self, items: Iterable[T]) -> bool:
        new_set = set(items)
        if new_set == self._current:
            return False
        self._current = new_set
        return True

    def clear(self) -> bool:
        if not self._current:
            return False
        self._current.clear()
        return True

    def sync_items(self, items: list[int]):
        self._current = items
        self.reset_snapshot()

    @property
    def is_dirty(self) -> bool:
        return self._loaded and self._current != self._initial

    @property
    def added(self) -> Set[T]:
        return self._current - self._initial

    @property
    def removed(self) -> Set[T]:
        return self._initial - self._current

    def reset_snapshot(self):
        """同步成功后调用，重置快照"""
        self._loaded = True
        self._initial = set(self._current)


