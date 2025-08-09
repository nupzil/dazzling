import json
from typing import Any, Type, Callable, Awaitable, Dict, List
from infrastructure.messaging.interfaces.eventbus import EventBus
from aio_pika import ExchangeType, Exchange, Message, DeliveryMode
from aio_pika.abc import AbstractChannel, AbstractIncomingMessage, AbstractRobustConnection


class RabbitMQEventBus(EventBus):
    """
    1. 支持多实例只需要 exchange_name 不同，相当于多通道事件互相隔离
    2. 非线程安全，这要求需要在启动前注册所有 handler
    3. handler 必须是异步函数，都需要保证不会抛出异常
    5. start_consuming 是非阻塞的
    6. 要求 Event 是一个 class 它需要具有 type(event).__name__ 属性与 event.__dict__ 属性
    7. Event 可以要求符合一个借口的，这样更安全，但是会增加耦合
    """

    def __init__(self, connection: AbstractRobustConnection, exchange_name: str):
        self._started: bool = False
        self._exchange: Exchange
        self._exchange_name = exchange_name
        self._channel: AbstractChannel
        self._connection: AbstractRobustConnection = connection
        self._handlers: Dict[Type[Any], List[Callable[[Any], Awaitable[None]]]] = {}

    async def _connect(self):
        self._channel = await self._connection.channel()
        self._exchange = await self._channel.declare_exchange(
            durable=True,
            type=ExchangeType.FANOUT,
            name=self._exchange_name,
        )

    async def start(self):
        if self._started:
            return
        self._started = True
        await self._connect()
        await self._start_consuming()

    async def close(self):
        if self._channel:
            await self._channel.close()

    def subscribe(self, event_type: Type[Any], handler: Callable[[Any], Awaitable[None]]) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    async def publish(self, event: Any) -> None:
        assert self._exchange, "Must call `connect()` before publish"
        message = {
            "payload": event.__dict__,
            "type": type(event).__name__,
        }
        await self._exchange.publish(
            # fanout 无需 routing_key
            routing_key="",
            message=Message(
                content_type="application/json",
                body=json.dumps(message).encode(),
                delivery_mode=DeliveryMode.PERSISTENT,  # 消息持久化
            ),
        )

    async def _start_consuming(self) -> None:
        queue = await self._channel.declare_queue(exclusive=True)
        await queue.bind(self._exchange)
        await queue.consume(self._on_message)

    async def _on_message(self, message: AbstractIncomingMessage) -> None:
        async with message.process():
            try:
                data = json.loads(message.body)
                type_str = data["type"]
                payload = data["payload"]

                for event_type, handlers in self._handlers.items():
                    if event_type.__name__ == type_str:
                        instance = event_type(**payload)
                        for handler in handlers:
                            try:
                                await handler(instance)
                            except Exception as e:
                                print(f"[EventBus] Failed to handle message: {e}")
            except Exception as e:
                print(f"[EventBus] Failed to handle message: {e}")
