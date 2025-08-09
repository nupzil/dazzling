import abc
from typing import Optional, Any, Dict

MessageType = Any


class PullMessageQueue(abc.ABC):
    @abc.abstractmethod
    async def connect(self) -> None: ...

    @abc.abstractmethod
    async def disconnect(self) -> None: ...

    @abc.abstractmethod
    async def pull_message(self, timeout: Optional[float] = None) -> Optional[MessageType]: ...

    @abc.abstractmethod
    async def ack_message(self, message: MessageType) -> None: ...

    @abc.abstractmethod
    async def reject_message(self, message: MessageType, requeue: bool = True) -> None: ...


class PushMessageQueue(abc.ABC):
    @abc.abstractmethod
    async def connect(self) -> None: ...

    @abc.abstractmethod
    async def disconnect(self) -> None: ...

    @abc.abstractmethod
    async def push_message(self, message: MessageType, **kwargs: Any) -> None: ...

    @abc.abstractmethod
    async def get_queue_info(self) -> Dict[str, Any]: ...
