import json
import logging
from typing import Callable, Awaitable, Optional
from aio_pika.abc import AbstractIncomingMessage, AbstractRobustConnection
from aio_pika import Message, DeliveryMode, RobustChannel, Queue, ExchangeType

logger = logging.getLogger(__name__)


class RabbitMQPushQueue:
    """
    异步消息队列（协程安全的）

    1. 失败不重试，立即进入死信队列
    2. 消息持久化，不消费一直在
    3. 断开连接 or 崩溃自动重新入队
    """

    def __init__(self, *, connection: AbstractRobustConnection, queue_name: str):
        self._queue: Optional[Queue] = None
        self._queue_name: str = queue_name
        self._channel: Optional[RobustChannel] = None
        self._dlq_name = f"{self._queue_name}_dlq"
        self._connection: AbstractRobustConnection = connection
        self._dead_letter_exchange: str = f"{queue_name}.dlx"

    async def connect(self) -> None:
        self._channel = await self._connection.channel()

        # 声明死信交换机（fanout，默认行为是投递给绑定的死信队列）
        await self._channel.declare_exchange(
            # 消息持久化
            durable=True,
            type=ExchangeType.FANOUT,
            name=self._dead_letter_exchange,
        )

        # 声明主队列，附加 DLX
        args = {"x-dead-letter-exchange": self._dead_letter_exchange}
        self._queue = await self._channel.declare_queue(
            # 消息持久化
            durable=True,
            arguments=args,
            name=self._queue_name,
        )

        # 声明死信队列
        await self._channel.declare_queue(
            # 确保死信队列也是持久化的
            durable=True,
            name=self._dlq_name,
            # 死信队列通常不需要自己的死信配置，但你可以根据需求添加
            # arguments={}
        )

        # --- 3. 将死信队列 (DLQ) 绑定到死信交换机 (DLX) ---
        # 由于 DLX 是 fanout 类型，路由键可以为空字符串 ""
        await self._channel.channel.queue_bind(
            # fanout 交换机通常使用空路由键，它会广播给所有绑定的队列
            routing_key="",
            queue=self._dlq_name,
            exchange=self._dead_letter_exchange,
        )

    async def close(self):
        if self._channel:
            await self._channel.close()

    async def publish(self, payload: dict) -> None:
        message = Message(
            body=json.dumps(payload).encode(),
            # 消息类型（可用于消费者识别）
            content_type="application/json",
            # 设置为持久化消息（1=非持久，2=持久）
            delivery_mode=DeliveryMode.PERSISTENT,
        )
        await self._channel.default_exchange.publish(message=message, routing_key=self._queue_name)

    async def consume(self, handler: Callable[[dict], Awaitable[None]]):
        async def on_message(message: AbstractIncomingMessage):
            async with message.process(requeue=False):  # 失败后不重试，直接死信
                try:
                    payload = json.loads(message.body)
                    await handler(payload)
                except Exception as e:
                    # 马上进入死信队列
                    raise

        await self._queue.consume(on_message)
