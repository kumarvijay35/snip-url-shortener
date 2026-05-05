import random
import string
from django.core.cache import cache

ALPHABET = string.ascii_letters + string.digits


def generate_short_code(length: int = 7) -> str:
    return ''.join(random.choices(ALPHABET, k=length))


def get_unique_short_code(length: int = 7, max_attempts: int = 10) -> str:
    from .models import ShortenedURL
    for _ in range(max_attempts):
        code = generate_short_code(length)
        if not ShortenedURL.objects.filter(short_code=code).exists():
            return code
    return generate_short_code(length + 1)


# Cache keys
CACHE_URL_KEY = 'url:{code}'
CACHE_CLICK_KEY = 'clicks:{code}'
CACHE_TTL = 60 * 60 * 24  # 24 hours


def cache_set_url(code: str, original_url: str) -> None:
    cache.set(CACHE_URL_KEY.format(code=code), original_url, CACHE_TTL)


def cache_get_url(code: str):
    return cache.get(CACHE_URL_KEY.format(code=code))


def cache_increment_clicks(code: str) -> int:
    key = CACHE_CLICK_KEY.format(code=code)
    try:
        cache.add(key, 0, CACHE_TTL)
        return cache.incr(key)
    except ValueError:
        cache.set(key, 1, CACHE_TTL)
        return 1


def cache_get_clicks(code: str):
    return cache.get(CACHE_CLICK_KEY.format(code=code))


def get_client_ip(request) -> str:
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')
