from collections import defaultdict, deque
from time import time

from fastapi import HTTPException, Request

from app.settings import settings

_hits: dict[str, deque[float]] = defaultdict(deque)


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def enforce_rate_limit(request: Request, action: str) -> None:
    window = settings.rate_limit_window_seconds or 60
    max_attempts = settings.rate_limit_max_attempts or 8
    key = f"{action}:{_client_ip(request)}"
    now = time()
    bucket = _hits[key]
    while bucket and now - bucket[0] > window:
        bucket.popleft()
    if len(bucket) >= max_attempts:
        raise HTTPException(status_code=429, detail="Too many attempts. Try again later")
    bucket.append(now)
