import json

from flask import current_app
from redis import Redis
from redis.exceptions import RedisError


TREK_CACHE_PREFIX = "tma:treks:"


def _client():
    return Redis.from_url(
        current_app.config["CACHE_REDIS_URL"],
        decode_responses=True,
        socket_connect_timeout=1,
        socket_timeout=1,
    )


def redis_available():
    try:
        return bool(_client().ping())
    except RedisError:
        return False


def get_json(key):
    """Read JSON from Redis. If Redis is down, return None gracefully."""
    try:
        raw = _client().get(key)
        if not raw:
            return None
        return json.loads(raw)
    except (RedisError, json.JSONDecodeError):
        return None


def set_json(key, value, timeout=None):
    """Store JSON in Redis with an expiry. Returns True when cached."""
    timeout = timeout or current_app.config["CACHE_DEFAULT_TIMEOUT"]
    try:
        _client().setex(key, timeout, json.dumps(value))
        return True
    except RedisError:
        return False


def clear_trek_cache():
    """Delete only TMA trek-list cache keys, never Celery broker keys."""
    try:
        client = _client()
        keys = list(client.scan_iter(match=f"{TREK_CACHE_PREFIX}*"))
        if keys:
            client.delete(*keys)
        return True
    except RedisError:
        return False
