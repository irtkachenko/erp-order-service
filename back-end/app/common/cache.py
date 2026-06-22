"""In-memory cache with TTL for frequently accessed, rarely changed data.

Кешує лише результат БД-запиту з урахуванням skip/limit — 
ніколи не завантажує всю таблицю в пам'ять.
"""

from cachetools import TTLCache

# Кеш для списків клієнтів — TTL 60 секунд, до 10 різних сторінок
clients_cache: TTLCache = TTLCache(maxsize=10, ttl=60)

# Кеш для списків товарів — TTL 60 секунд, до 10 різних сторінок
products_cache: TTLCache = TTLCache(maxsize=10, ttl=60)
