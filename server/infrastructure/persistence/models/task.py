from typing import Optional
from datetime import datetime
from sqlalchemy import BigInteger, func, DateTime

from shared.enums import TaskStatus
from domain.entities import TaskEntity
from infrastructure.persistence.database import Base
from sqlalchemy import Column, String, Integer, Text
from infrastructure.persistence.helper.enum_type import EnumType


class Task(Base):
    __tablename__ = "tasks"

    id: int = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    title: str = Column(String(255), nullable=False, comment="任务标题")
    total: int = Column(Integer, default=0, comment="总处理量")
    fail: int = Column(Integer, default=0, comment="失败处理数")
    success: int = Column(Integer, default=0, comment="成功处理数")
    message: str = Column(Text, default="", comment="任务状态信息")
    status: TaskStatus = Column(EnumType(TaskStatus), nullable=False, default=TaskStatus.PENDING, comment="任务状态")
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now(), comment="任务创建时间")
    updated_at: datetime = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="最后更新时间"
    )

    @classmethod
    def create(
        cls,
        *,
        title: str,
        total: Optional[int] = None,
        fail: Optional[int] = None,
        success: Optional[int] = None,
        message: Optional[str] = None,
        status: Optional[TaskStatus] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ):
        data = locals()
        data.pop("cls")
        return cls(**data)

    @classmethod
    def from_entity(cls, entity: TaskEntity) -> "Task":
        return cls.create(
            title=entity.title,
            total=entity.total,
            fail=entity.fail,
            success=entity.success,
            message=entity.message,
            status=entity.status,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    def to_entity(self) -> TaskEntity:
        return TaskEntity(
            id=self.id,
            title=self.title,
            total=self.total,
            fail=self.fail,
            status=self.status,
            success=self.success,
            message=self.message,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )
