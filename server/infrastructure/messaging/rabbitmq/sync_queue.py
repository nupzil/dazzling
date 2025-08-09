import time
import json
from typing import Optional
from pika import BlockingConnection, BasicProperties
from pika.adapters.blocking_connection import BlockingChannel


# 手动拉取式消费的队列
class RabbitMQSyncPullQueue:
    """
    同步消息队列（非线程安全 BlockingConnection 与 Channel 都不是线程安全的）

    1. 失败不重试，立即进入死信队列
    2. 消息持久化，不消费一直在
    3. 断开连接 or 崩溃自动重新入队
    """

    def __init__(self, *, queue_name: str, connection: BlockingConnection, dead_letter_exchange: str = None):
        self._queue_name = queue_name
        self._channel: Optional[BlockingChannel] = None
        self._connection: BlockingConnection = connection
        self._dlq_name = f"{self._queue_name}_dlq"
        self._dlx_name = dead_letter_exchange or f"{queue_name}.dlx"

    def connect(self):
        self._channel = self._connection.channel()

        # 声明死信交换机
        self._channel.exchange_declare(
            # 消息持久化
            durable=True,
            # fanout 会将死信广播到所有绑定到它的队列
            exchange_type="fanout",
            exchange=self._dlx_name,
        )

        # 声明死信队列
        self._channel.queue_declare(
            # 确保死信队列也是持久化的
            durable=True,
            queue=self._dlq_name,
            # 死信队列通常不需要自己的死信配置，但你可以根据需求添加
            # arguments={}
        )

        # --- 3. 将死信队列 (DLQ) 绑定到死信交换机 (DLX) ---
        # 由于 DLX 是 fanout 类型，路由键可以为空字符串 ""
        self._channel.queue_bind(
            exchange=self._dlx_name,
            queue=self._dlq_name,
            # fanout 交换机通常使用空路由键，它会广播给所有绑定的队列
            routing_key="",
        )

        # 声明主队列，绑定 DLX
        self._channel.queue_declare(
            # 消息持久化
            durable=True,
            queue=self._queue_name,
            arguments={"x-dead-letter-exchange": self._dlx_name},
        )

    def publish(self, payload: dict):
        self._channel.basic_publish(
            # 使用默认交换机（direct 类型）
            exchange="",
            # 直接将消息投递到这个队列
            routing_key=self._queue_name,
            body=json.dumps(payload).encode(),
            properties=BasicProperties(
                # 设置为持久化消息（1=非持久，2=持久）
                delivery_mode=2,
                # 消息类型（可用于消费者识别）
                content_type="application/json",
            ),
        )

    def close(self):
        if self._channel and self._channel.is_open:
            self._channel.close()

    def blocking_get(self, timeout: int = 30) -> tuple[int, str] | tuple[None, None]:
        deadline = time.time() + timeout
        while time.time() < deadline:
            method_frame, header_frame, body = self._channel.basic_get(queue=self._queue_name, auto_ack=False)
            if method_frame:
                return method_frame.delivery_tag, body.decode()
            time.sleep(0.2)
        return None, None

    def ack(self, delivery_tag: int):
        self._channel.basic_ack(delivery_tag=delivery_tag)

    def reject(self, delivery_tag: int):
        self._channel.basic_nack(delivery_tag=delivery_tag, requeue=False)
