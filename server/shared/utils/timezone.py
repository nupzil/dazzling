from datetime import datetime
import pytz

# 数据库都是 UTC，处理所有的时间都必须使用这里的方法进行转化
# === 时区对象 ===
UTC = pytz.utc
SHANGHAI = pytz.timezone("Asia/Shanghai")


# === 常用时间获取函数 ===
def now_utc() -> datetime:
    """获取当前 UTC 时间（带时区）"""
    return datetime.now(UTC)


def now_shanghai() -> datetime:
    """获取当前北京时间（带时区）"""
    return datetime.now(SHANGHAI)


def utc_from_timestamp(timestamp: float) -> datetime:
    """从时间戳创建 UTC 时间"""
    return datetime.fromtimestamp(timestamp, tz=UTC)
