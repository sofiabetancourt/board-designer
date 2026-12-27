from datetime import date, timedelta

import pytest

from rate_limiter import DAILY_LIMIT, VISITOR_LIMIT, LimitReached, RateLimiter


def use_up(limiter, visitor, times):
    for _ in range(times):
        limiter.use(visitor)


def test_one_visitor_is_stopped_at_their_limit():
    limiter = RateLimiter()
    use_up(limiter, "ana", VISITOR_LIMIT)
    with pytest.raises(LimitReached):
        limiter.use("ana")
    limiter.use("ben")  # someone else can still use it


def test_request_21_is_blocked_for_everyone():
    limiter = RateLimiter()
    for number in range(DAILY_LIMIT):
        limiter.use(f"visitor-{number}")
    with pytest.raises(LimitReached):
        limiter.use("someone-new")


def test_limits_reset_the_next_day():
    day = [date(2027, 1, 1)]
    limiter = RateLimiter(today=lambda: day[0])
    use_up(limiter, "ana", VISITOR_LIMIT)
    day[0] += timedelta(days=1)
    limiter.use("ana")


def test_a_refund_gives_the_use_back():
    limiter = RateLimiter()
    use_up(limiter, "ana", VISITOR_LIMIT)
    limiter.refund("ana")
    limiter.use("ana")
