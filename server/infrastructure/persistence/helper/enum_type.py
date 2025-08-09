import enum
from enum import Enum
from typing import Optional, Any, TypeVar
from sqlalchemy.types import TypeDecorator, String

E = TypeVar("E", bound=enum.Enum)


class EnumType(TypeDecorator):

    impl = String
    cache_ok = True

    def __init__(self, enum_class: type[Enum], *args, **kwargs):
        if not issubclass(enum_class, Enum):
            raise TypeError("EnumType only supports Enum subclasses.")
        self.enum_class = enum_class
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value: Optional[E], dialect: Any) -> Optional[str]:
        if value is None:
            return None
        if isinstance(value, self.enum_class):
            return str(value.value)
        if isinstance(value, str):
            return value
        raise ValueError(f"Unsupported enum value: {value}")

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        try:
            return self.enum_class(value)
        except ValueError as e:
            raise ValueError(
                f"Invalid value '{value}' for enum {self.enum_class.__name__}. "
                f"Expected one of: {[e.value for e in self.enum_class]}"
            ) from e
