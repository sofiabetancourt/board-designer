"""Daily limits on requests that call Gemini. Kept in memory."""

from collections import Counter
from datetime import date, datetime, timezone
from threading import Lock

DAILY_LIMIT = 20  # screens generated or changed, for the whole demo
VISITOR_LIMIT = 8  # the same, for one visitor
DAILY_ANALYSES = 10  # boards analyzed, for the whole demo
VISITOR_ANALYSES = 3  # the same, for one visitor


class LimitReached(Exception):
    pass


def _today() -> date:
    return datetime.now(timezone.utc).date()


class RateLimiter:
    def __init__(
        self,
        daily_limit=DAILY_LIMIT,
        visitor_limit=VISITOR_LIMIT,
        thing="designs",  # used in the message to the visitor
        today=_today,
    ):
        self._daily_limit = daily_limit
        self._visitor_limit = visitor_limit
        self._thing = thing
        self._today = today  # tests pass a fake clock here
        self._day = today()
        self._counts: Counter[str] = Counter()  # visitor -> uses today
        # Two requests can arrive at once; only one may count at a time.
        self._lock = Lock()

    def _start_new_day_if_needed(self):
        if self._today() != self._day:
            self._day = self._today()
            self._counts.clear()

    def use(self, visitor: str):
        """Count one use, or raise LimitReached without counting it."""
        with self._lock:
            self._start_new_day_if_needed()
            if self._counts.total() >= self._daily_limit:
                raise LimitReached(
                    "The demo has reached its limit for today. "
                    "Please come back tomorrow."
                )
            if self._counts[visitor] >= self._visitor_limit:
                raise LimitReached(
                    f"You've used your {self._visitor_limit} {self._thing} "
                    "for today. "
                    "Please come back tomorrow."
                )
            self._counts[visitor] += 1

    def refund(self, visitor: str):
        """Give a use back, for when Gemini never answered."""
        with self._lock:
            if self._counts[visitor] > 0:
                self._counts[visitor] -= 1
