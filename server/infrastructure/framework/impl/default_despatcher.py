from typing import Dict, Type, Any
import logging

from infrastructure.framework.core.dispatcher import Dispatcher, HandlerFunction

_logger = logging.getLogger(__name__)


def get_callable_name(func):
    try:
        class_name = func.__self__.__class__.__name__
        method_name = func.__name__
        return f"{class_name}.{method_name}"
    except AttributeError:
        qualname = func.__qualname__
        module = func.__module__
        return f"{module}.{qualname}"


class DefaultDispatcher(Dispatcher):
    """
    必须在程序启动时完成所以注册，那么后面就没有修改了，是只读的，就无需考虑线程安全、异步安全问题。
    """

    def __init__(self):
        self.table: Dict[Type, HandlerFunction] = {}

    def get_registered_types(self) -> list[Type]:
        return list(self.table.keys())

    def subscribe(self, event_type: Type[Any], handler: HandlerFunction) -> None:
        if event_type in self.table:
            raise ValueError(f"Handler for {event_type.__name__} already registered.")
        self.table[event_type] = handler
        _logger.debug(f"Subscribed handler for event type: {event_type.__name__}")

    async def dispatch(self, event: Any) -> Any:
        func = self.table.get(type(event))
        if not func:
            raise RuntimeError(f"No handler for event type: {type(event)}")
        _logger.debug(f"\033[91mcall:{event.__class__.__name__}\033[0m handler: {get_callable_name(func)}")
        return await func(event)
