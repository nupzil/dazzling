from typing import Any, Type, Dict

from infrastructure.messaging.interfaces.eventbus import EventBus, handle_fn


# 必须在程序启动时完成所以注册，那么后面就没有修改了，是只读的，就无需考虑线程安全、异步安全问题。
class UnsafeMemoryEventBus(EventBus):

    def __init__(self):
        self.table: Dict[Type, handle_fn] = {}

    def get_registered_types(self) -> list[Type]:
        return list(self.table.keys())

    def subscribe(self, event_type: Type[Any], handler: handle_fn) -> None:
        if event_type in self.table:
            raise ValueError(f"Handler for {event_type.__name__} already registered.")
        self.table[event_type] = handler

    async def publish(self, event: Any) -> None:
        func = self.table.get(type(event))
        if not func:
            raise RuntimeError(f"No handler for event type: {type(event)}")
        return await func(event)
