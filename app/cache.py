"""Redis access: a simple page-view counter."""

import redis
from flask import current_app, g

VISITS_KEY = "board:visits"


def get_redis() -> redis.Redis:
    if "redis" not in g:
        g.redis = redis.Redis.from_url(current_app.config["REDIS_URL"], decode_responses=True)
    return g.redis


def count_visit() -> int:
    return int(get_redis().incr(VISITS_KEY))


def get_visits() -> int:
    return int(get_redis().get(VISITS_KEY) or 0)
