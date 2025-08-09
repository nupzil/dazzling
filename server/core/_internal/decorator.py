from typing import List, Type, Tuple, Any
from .handler import HandlerProtocol, TaskHandlerProtocol

REGISTERED_TASKS_HANDLERS: List[Type[TaskHandlerProtocol]] = []
REGISTERED_EVENT_HANDLERS: List[Tuple[Type[Any], Type[HandlerProtocol]]] = []


def register_event_handler(event_type: Type[Any]):
    def docorator(func):
        REGISTERED_EVENT_HANDLERS.append((event_type, func))
        return func

    return docorator


def register_task_handler(factory):
    REGISTERED_TASKS_HANDLERS.append(factory)
    return factory
