import hmac
import time
import hashlib


def generate_signed_url(*, path: str, secret: str, ttl_sec: int) -> str:
    expires = int(time.time()) + ttl_sec
    payload = f"{path}:{expires}"
    token = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{path}?expires={expires}&token={token}"
