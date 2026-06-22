"""In-memory cache with TTL for frequently accessed, rarely changed data."""

from cachetools import TTLCache

# Кеш для списків клієнтів — TTL 60 секунд, макс 1 запис (список завжди один)
clients_cache: TTLCache = TTLCache(maxsize=1, ttl=60)

# Кеш для списків товарів — TTL 60 секунд, макс 1 запис
products_cache: TTLCache = TTLCache(maxsize=1, ttl=60)
