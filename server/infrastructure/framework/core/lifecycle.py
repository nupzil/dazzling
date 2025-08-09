import abc
from typing import TypeVar, Generic

from infrastructure.framework.core.context import ContextAbstract

C = TypeVar("C", bound=ContextAbstract)


class Lifecycle(Generic[C], abc.ABC):

    @abc.abstractmethod
    async def setup(self, context: C) -> None:
        pass

    @abc.abstractmethod
    async def shutdown(self, context: C) -> None:
        pass
