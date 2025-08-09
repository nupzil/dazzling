import abc
from typing import Type, Callable, Any, Awaitable

HandlerFunction = Callable[[Any], Awaitable[Any]]


class Subscriber(abc.ABC):
    @abc.abstractmethod
    def subscribe(self, event_type: Type[Any], handler: HandlerFunction) -> None:
        pass


class Dispatcher(Subscriber):

    @abc.abstractmethod
    async def dispatch(self, event: Any) -> Any:
        pass
