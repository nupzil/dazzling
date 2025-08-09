import abc
from typing import Any, Type, Callable

from .context import AppContext
from .dependencies import extract_matching_args
from infrastructure.scheduler import TaskDefinition


class HandlerProtocol(abc.ABC):

    @abc.abstractmethod
    async def handle(self, event: Any): ...

    async def __call__(self, params: Any) -> Any:
        return await self.handle(params)


class TaskHandlerProtocol(abc.ABC):

    @abc.abstractmethod
    def get_task_definition(self) -> TaskDefinition: ...


# 自动从 dependencies 中查询需要的依赖并注入进去
def handler_factory(handler_cls: Type[HandlerProtocol], context: AppContext) -> Callable:
    assert isinstance(context, AppContext)
    kwargs = extract_matching_args(handler_cls, context.dependencies)
    return handler_cls(**kwargs).handle
