"""
utils/rate_limiter.py
─────────────────────
Simple in-memory rate limiter to prevent bot spam.
Limits: 20 messages per minute per user.
"""

import time
from collections import defaultdict, deque
from loguru import logger


class RateLimiter:
    """
    Sliding window rate limiter.
    Default: max 20 messages per 60 seconds per user.
    """

    def __init__(self, max_requests: int = 20, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window = window_seconds
        self._windows: dict[int, deque] = defaultdict(deque)
        self._warned: set[int] = set()

    def is_allowed(self, user_id: int) -> bool:
        """Check if a user is within rate limits. Returns True if allowed."""
        now = time.time()
        window = self._windows[user_id]

        # Remove timestamps outside the window
        while window and now - window[0] > self.window:
            window.popleft()

        if len(window) >= self.max_requests:
            if user_id not in self._warned:
                logger.warning(f"⚠️ Rate limit hit for user {user_id}")
                self._warned.add(user_id)
            return False

        self._warned.discard(user_id)
        window.append(now)
        return True

    def get_rate_limit_message(self) -> str:
        return (
            "⚠️ *Slow down!*\n\n"
            "You're sending messages too fast. Please wait a moment before sending again.\n"
            "This helps us serve everyone better! 😊"
        )

    def reset(self, user_id: int) -> None:
        """Manually reset rate limit for a user (e.g., after ban lift)."""
        self._windows[user_id].clear()
        self._warned.discard(user_id)


# ── Singleton instance ────────────────────────────────────────────────────────
rate_limiter = RateLimiter(max_requests=20, window_seconds=60)
