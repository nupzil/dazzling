from abc import ABC, abstractmethod
from typing import Callable, Awaitable, Any, Type

handle_fn = Callable[[Any], Awaitable[None]]


class EventBus(ABC):

    @abstractmethod
    async def publish(self, event: Any) -> None:
        pass

    @abstractmethod
    def subscribe(self, event_type: Type[Any], handle: handle_fn) -> None:
        pass

    def register_handler(self, event_type: Type[Any]) -> Callable[[handle_fn], handle_fn]:
        def decorator(func: handle_fn):
            self.subscribe(event_type, func)
            return func

        return decorator
