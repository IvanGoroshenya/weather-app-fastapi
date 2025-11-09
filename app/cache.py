import time
from typing import Dict, Any

_weather_cache: Dict[str, tuple[Dict[str, Any], float]] = {}
CACHE_TTL = 300

def get_cached_weather(city: str) -> Dict[str, Any] | None:
    if city.lower() in _weather_cache:
        data, timestamp = _weather_cache[city.lower()]
        if time.time() - timestamp < CACHE_TTL:
            return data
    return None

def set_cached_weather(city: str, data: Dict[str, Any]):
    _weather_cache[city.lower()] = (data, time.time())