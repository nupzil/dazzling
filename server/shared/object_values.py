from pydantic import BaseModel, Field


class LabeledValue(BaseModel):
    label: str = Field(..., description="显示名称")
    value: str = Field(..., description="实际值")


class Attribute(BaseModel):
    key: str = Field(..., description="属性键")
    value: str = Field(..., description="属性值")


class EntityRef(BaseModel):
    id: int = Field(..., description="ID")
    name: str = Field(..., description="名称")
