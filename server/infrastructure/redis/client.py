from redis.asyncio import Redis, ConnectionPool


def create_redis_client(url: str) -> Redis:
    pool = ConnectionPool.from_url(url, max_connections=50)
    return Redis(connection_pool=pool, decode_responses=True)
