from redis import Redis
from redis.connection import ConnectionPool


def create_sync_redis_client(url: str) -> Redis:
    pool = ConnectionPool.from_url(url, max_connections=10)
    return Redis(connection_pool=pool, decode_responses=True)
