"""
سرویس کش
SRP: فقط مسئول caching
"""
from typing import Optional, Any, Dict
from datetime import datetime, timedelta


class CacheService:
    """سرویس کش ساده با TTL"""
    
    def __init__(self, ttl_seconds: int = 3600):
        self._cache: Dict[str, tuple[Any, datetime]] = {}
        self._ttl = timedelta(seconds=ttl_seconds)
    
    def get(self, key: str) -> Optional[Any]:
        """دریافت از کش"""
        if key not in self._cache:
            return None
        
        value, timestamp = self._cache[key]
        
        # بررسی انقضا
        if datetime.now() - timestamp > self._ttl:
            del self._cache[key]
            return None
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """ذخیره در کش"""
        self._cache[key] = (value, datetime.now())
    
    def clear(self) -> None:
        """پاک کردن کش"""
        self._cache.clear()
    
    def get_stats(self) -> dict:
        """آمار کش"""
        return {
            'size': len(self._cache),
            'ttl_seconds': self._ttl.total_seconds()
        }
