from enum import Enum
from typing import Callable, Awaitable, Union, Any
from collections import defaultdict

HookFunc = Union[Callable[[], None], Callable[[], Awaitable[None]]]
HookWithContext = Union[
    Callable[[Any], None],
    Callable[[Any], Awaitable[None]],
]


class LifecyclePhase(str, Enum):
    BEFORE_SETUP = "before_setup"
    AFTER_SETUP = "after_setup"
    BEFORE_SHUTDOWN = "before_shutdown"
    AFTER_SHUTDOWN = "after_shutdown"


class LifecycleHookManager:
    def __init__(self):
        self._hooks: dict[LifecyclePhase, list[HookWithContext]] = defaultdict(list)

    def register(self, phase: LifecyclePhase, func: HookWithContext):
        self._hooks[phase].append(func)

    async def run(self, phase: LifecyclePhase, context):
        for hook in self._hooks.get(phase, []):
            result = hook(context)

            if result is not None and hasattr(result, "__await__"):
                await result
