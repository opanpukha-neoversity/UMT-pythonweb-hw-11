from collections import defaultdict, deque
from time import time

from fastapi import Depends, HTTPException, status

from src.conf.config import get_settings
from src.database.models import User
from src.services.auth import get_current_user

settings = get_settings()
_request_store: dict[int, deque[float]] = defaultdict(deque)


def limit_me_requests(current_user: User = Depends(get_current_user)) -> User:
    now = time()
    user_requests = _request_store[current_user.id]
    window_start = now - settings.rate_limit_window_seconds

    while user_requests and user_requests[0] < window_start:
        user_requests.popleft()

    if len(user_requests) >= settings.rate_limit_me:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded for /me. Max {settings.rate_limit_me} requests per {settings.rate_limit_window_seconds} seconds",
        )

    user_requests.append(now)
    return current_user
