from pydantic import Field, BaseModel
from datetime import datetime

from shared.enums import TaskStatus
from infrastructure.persistence.models import Task


class SchedulerTaskResult(BaseModel):
    id: str = Field(..., description="任务ID")
    name: str = Field(..., description="任务名称")
    trigger: str = Field(..., description="触发器")
    next_run_time: str = Field(..., description="下次运行时间")
    pending: bool = Field(..., description="是否挂起(已调度，未运行)")
    max_instances: int = Field(..., description="最大实例数")
    is_paused: bool = Field(..., description="是否暂停")

    @staticmethod
    def from_dict(data: dict) -> "SchedulerTaskResult":
        return SchedulerTaskResult(**data)


class TaskResult(BaseModel):
    id: int = Field(..., description="任务ID")
    title: str = Field(..., description="总处理量")
    total: int = Field(..., description="总处理量")
    fail: int = Field(..., description="失败处理数")
    success: int = Field(..., description="成功处理数")
    message: str = Field(..., description="任务状态信息")
    status: TaskStatus = Field(..., description="任务状态")
    created_at: datetime = Field(..., description="任务创建时间")
    updated_at: datetime = Field(..., description="最后更新时间")

    @staticmethod
    def from_model(model: Task) -> "TaskResult":
        return TaskResult(
            id=model.id,
            title=model.title,
            total=model.total,
            fail=model.fail,
            status=model.status,
            success=model.success,
            message=model.message,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
