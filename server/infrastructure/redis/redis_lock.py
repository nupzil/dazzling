from redis import Redis
from redis.lock import Lock


class SimpleRedisLock:
    """
    轻量级 Redis 分布式锁（基于 redis-py）

    特性：
    - 非阻塞尝试加锁（抢不到立即返回）
    - 锁具备过期时间，支持程序崩溃自动释放
    - 适用于容忍重复执行的场景（如上传任务）
    - Redis 为单实例部署，网络延迟低

    注意事项：
    - 无自动续期机制（长时间任务可能意外过期）
    - 若任务长时间挂起，锁可能被释放后其他实例重复执行
    - 推荐避免手动 .delete() 删除锁，应使用 .release() 并比较 token，防止误删其他实例锁
    """

    def __init__(self, redis: Redis, lock_prefix: str = "lock", default_timeout: int = 7200):
        self.redis = redis
        self.lock_prefix = lock_prefix
        self.default_timeout = default_timeout

    def _get_key(self, name: str) -> str:
        return f"{self.lock_prefix}:{name}"

    def acquire(self, name: str, timeout: int = None) -> tuple[bool, Lock]:
        key = self._get_key(name)
        ttl = timeout or self.default_timeout
        lock = self.redis.lock(key, timeout=ttl)

        acquired = lock.acquire(blocking=False)
        return acquired, lock
