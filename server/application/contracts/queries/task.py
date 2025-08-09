from typing import List, Optional
from pydantic import BaseModel, Field

from application.contracts.common import Pager
from shared.enums import TaskStatus


class TaskQuery(BaseModel):
    pager: Pager = Field(default_factory=Pager, description="分页参数")
    status: Optional[List[TaskStatus]] = Field(None, description="任务状态")


class TaskProgressQuery(BaseModel):
    task_id: int = Field(..., description="任务ID")


class SchedulerTaskQuery(BaseModel):
    pass
