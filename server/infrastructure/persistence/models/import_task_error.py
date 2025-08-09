from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import Column, BigInteger, func, DateTime

from infrastructure.persistence.database import Base


class ImportTaskError(Base):
    __tablename__ = "import_task_errors"

    id: int = Column(BigInteger, primary_key=True, autoincrement=True)
    error_info: dict = Column(JSONB, nullable=False)
    created_at: datetime = Column(DateTime(timezone=True), server_default=func.now())

    @classmethod
    def create(cls, *, error_info: dict) -> "ImportTaskError":
        return cls(error_info=error_info)
