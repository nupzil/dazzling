from _pydatetime import datetime
from dataclasses import dataclass
from typing import Optional

from shared.enums import TaskStatus


@dataclass
class TaskEntity:
    title: str
    total: int
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    fail: int = 0
    success: int = 0
    message: str = None
    status: TaskStatus = TaskStatus.PENDING

    def __post_init__(self):
        self.update_status()

    def is_completed(self) -> bool:
        return (self.success + self.fail) >= self.total

    def add_success(self, count: int = 1):
        self.success += count
        self.update_status()

    def add_fail(self, count: int = 1):
        self.fail += count
        self.update_status()

    def update_status(self):
        if not self.is_completed():
            return
        if self.fail == 0:
            self.status = TaskStatus.COMPLETED
            self.message = "所有任务都已完成！"
        else:
            self.status = TaskStatus.FAILED
            self.message = f"success: {self.success} fail: {self.fail}"

    @property
    def progress(self) -> float:
        if self.total == 0:
            return 0.0
        return (self.success + self.fail) / self.total

    @property
    def percent(self) -> int:
        return int(self.progress * 100)
