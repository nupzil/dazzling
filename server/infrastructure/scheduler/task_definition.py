from dataclasses import dataclass
from typing import Callable, Optional
from apscheduler.triggers.base import BaseTrigger


@dataclass
class TaskDefinition:
    func: Callable
    trigger: BaseTrigger
    id: str
    name: str
    # 最大同时运行实例数
    max_instances: int = 1
    # 替换已存在的同ID任务
    replace_existing: bool = True
    # 错过执行的宽限时间(秒)
    misfire_grace_time: Optional[int] = None
    # 合并错过的执行
    coalesce: bool = True
    # 位置参数
    args: tuple = ()
    # 关键字参数
    kwargs: dict = None

    def __post_init__(self):
        if self.kwargs is None:
            self.kwargs = {}
