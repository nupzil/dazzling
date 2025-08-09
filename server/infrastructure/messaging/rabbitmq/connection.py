import pika
import aio_pika
from aio_pika.abc import AbstractRobustConnection
from pika import BlockingConnection, URLParameters


def create_sync_rabbitmq_connection(*, amqp_url: str, heartbeat: int = 60, timeout: int = 30) -> BlockingConnection:
    """
    创建同步 RabbitMQ 连接（pika）

    Args:
        amqp_url (str): AMQP 连接地址，例如 amqp://user:pass@localhost:5672/
        heartbeat (int): 心跳间隔（秒），保持连接活性，默认 60s
        timeout (int): 阻塞超时时间，默认 30s

    Returns:
        pika.BlockingConnection: 同步连接对象（线程内复用）
    """
    params = URLParameters(amqp_url)
    params.heartbeat = heartbeat
    params.blocked_connection_timeout = timeout
    return BlockingConnection(params)


async def create_rabbitmq_connection(
    *, amqp_url: str, heartbeat: int = 60, timeout: int = 30
) -> AbstractRobustConnection:
    """
    创建异步 RabbitMQ 连接（aio-pika）

    Args:
        amqp_url (str): AMQP 连接地址
        timeout (int): 连接超时时间（秒）
        heartbeat (int): 心跳间隔（秒）

    Returns:
        aio_pika.RobustConnection: 支持断线重连的异步连接对象
    """
    return await aio_pika.connect_robust(url=amqp_url, timeout=timeout, heartbeat=heartbeat)
