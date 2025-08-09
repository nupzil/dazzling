from typing import List, Type, Tuple, Any

REGISTERED_QUERY_HANDLERS: List[Tuple[Type[Any], Any]] = []
REGISTERED_COMMAND_HANDLERS: List[Tuple[Type[Any], Any]] = []

"""
这里只是采集，它不管 Handler 是什么类型的，接收什么参数，那个有 Handler Factory 处理
"""


def register_query_handler(event_type: Type[Any]):
    def decorator(func):
        REGISTERED_QUERY_HANDLERS.append((event_type, func))
        return func

    return decorator


def register_command_handler(event_type: Type[Any]):
    def decorator(func):
        REGISTERED_COMMAND_HANDLERS.append((event_type, func))
        return func

    return decorator
