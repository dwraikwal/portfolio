"""Caching layer for data management."""

import logging
import pickle
import json
from abc import ABC, abstractmethod
from pathlib import Path
from datetime import datetime, timedelta
from typing import Any, Optional, Dict
import os

logger = logging.getLogger(__name__)


class Cache(ABC):
    """Abstract base class for cache implementations."""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any, ttl_seconds: int = 3600) -> None:
        """Set value in cache."""
        pass
    
    @abstractmethod
    def delete(self, key: str) -> None:
        """Delete key from cache."""
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """Clear entire cache."""
        pass
    
    @abstractmethod
    def exists(self, key: str) -> bool:
        """Check if key exists and is not expired."""
        pass


class MemoryCache(Cache):
    """In-memory cache implementation."""
    
    def __init__(self, max_size: int = 1000):
        """Initialize memory cache."""
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = max_size
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        
        # Check if expired
        if entry['expires_at'] and datetime.now() > entry['expires_at']:
            del self.cache[key]
            return None
        
        return entry['value']
    
    def set(self, key: str, value: Any, ttl_seconds: int = 3600) -> None:
        """Set value in cache."""
        # Simple eviction if cache is full
        if len(self.cache) >= self.max_size:
            # Remove oldest entry
            oldest_key = min(self.cache.keys(), 
                           key=lambda k: self.cache[k]['created_at'])
            del self.cache[oldest_key]
        
        self.cache[key] = {
            'value': value,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + timedelta(seconds=ttl_seconds) if ttl_seconds else None
        }
        logger.debug(f"Cached {key} with TTL {ttl_seconds}s")
    
    def delete(self, key: str) -> None:
        """Delete key from cache."""
        if key in self.cache:
            del self.cache[key]
    
    def clear(self) -> None:
        """Clear entire cache."""
        self.cache.clear()
        logger.info("Memory cache cleared")
    
    def exists(self, key: str) -> bool:
        """Check if key exists and is not expired."""
        return self.get(key) is not None


class DiskCache(Cache):
    """File-based disk cache implementation."""
    
    def __init__(self, cache_dir: str = "./data/cache"):
        """Initialize disk cache."""
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_file_path(self, key: str) -> Path:
        """Get file path for cache key."""
        # Use hash to avoid filesystem issues
        import hashlib
        hashed_key = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{hashed_key}.cache"
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        file_path = self._get_file_path(key)
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'rb') as f:
                entry = pickle.load(f)
            
            # Check if expired
            if entry['expires_at'] and datetime.now() > entry['expires_at']:
                file_path.unlink()
                return None
            
            return entry['value']
            
        except Exception as e:
            logger.error(f"Failed to read cache for {key}: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl_seconds: int = 3600) -> None:
        """Set value in cache."""
        file_path = self._get_file_path(key)
        
        try:
            entry = {
                'key': key,
                'value': value,
                'created_at': datetime.now(),
                'expires_at': datetime.now() + timedelta(seconds=ttl_seconds) if ttl_seconds else None
            }
            
            with open(file_path, 'wb') as f:
                pickle.dump(entry, f)
            
            logger.debug(f"Cached {key} to disk with TTL {ttl_seconds}s")
            
        except Exception as e:
            logger.error(f"Failed to cache {key}: {e}")
    
    def delete(self, key: str) -> None:
        """Delete key from cache."""
        file_path = self._get_file_path(key)
        if file_path.exists():
            file_path.unlink()
    
    def clear(self) -> None:
        """Clear entire cache."""
        import shutil
        shutil.rmtree(self.cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Disk cache cleared")
    
    def exists(self, key: str) -> bool:
        """Check if key exists and is not expired."""
        return self.get(key) is not None


class HybridCache(Cache):
    """Hybrid cache using both memory and disk."""
    
    def __init__(self, memory_cache_size: int = 100, disk_cache_dir: str = "./data/cache"):
        """Initialize hybrid cache."""
        self.memory_cache = MemoryCache(max_size=memory_cache_size)
        self.disk_cache = DiskCache(cache_dir=disk_cache_dir)
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache (memory first, then disk)."""
        # Try memory cache first
        value = self.memory_cache.get(key)
        if value is not None:
            logger.debug(f"Cache hit (memory) for {key}")
            return value
        
        # Fallback to disk cache
        value = self.disk_cache.get(key)
        if value is not None:
            logger.debug(f"Cache hit (disk) for {key}")
            # Restore to memory cache for faster future access
            self.memory_cache.set(key, value, ttl_seconds=3600)
            return value
        
        logger.debug(f"Cache miss for {key}")
        return None
    
    def set(self, key: str, value: Any, ttl_seconds: int = 3600) -> None:
        """Set value in both caches."""
        self.memory_cache.set(key, value, ttl_seconds)
        self.disk_cache.set(key, value, ttl_seconds)
    
    def delete(self, key: str) -> None:
        """Delete key from both caches."""
        self.memory_cache.delete(key)
        self.disk_cache.delete(key)
    
    def clear(self) -> None:
        """Clear both caches."""
        self.memory_cache.clear()
        self.disk_cache.clear()
    
    def exists(self, key: str) -> bool:
        """Check if key exists."""
        return self.memory_cache.exists(key) or self.disk_cache.exists(key)


class CacheManager:
    """Manages cache operations with convenience methods."""
    
    def __init__(self, cache_type: str = "memory"):
        """
        Initialize cache manager.
        
        Args:
            cache_type: "memory", "disk", or "hybrid"
        """
        if cache_type == "memory":
            self.cache = MemoryCache()
        elif cache_type == "disk":
            self.cache = DiskCache()
        elif cache_type == "hybrid":
            self.cache = HybridCache()
        else:
            raise ValueError(f"Unknown cache type: {cache_type}")
    
    def get_equity_data(self, ticker: str) -> Optional[Any]:
        """Get cached equity data."""
        return self.cache.get(f"equity:{ticker}")
    
    def set_equity_data(self, ticker: str, data: Any, ttl_hours: int = 24) -> None:
        """Cache equity data."""
        self.cache.set(f"equity:{ticker}", data, ttl_seconds=ttl_hours * 3600)
    
    def get_ranking(self, ranking_id: str) -> Optional[Dict]:
        """Get cached ranking."""
        return self.cache.get(f"ranking:{ranking_id}")
    
    def set_ranking(self, ranking_id: str, data: Dict, ttl_hours: int = 1) -> None:
        """Cache ranking."""
        self.cache.set(f"ranking:{ranking_id}", data, ttl_seconds=ttl_hours * 3600)
    
    def get_portfolio_metrics(self, portfolio_id: str) -> Optional[Dict]:
        """Get cached portfolio metrics."""
        return self.cache.get(f"portfolio_metrics:{portfolio_id}")
    
    def set_portfolio_metrics(self, portfolio_id: str, metrics: Dict, ttl_hours: int = 1) -> None:
        """Cache portfolio metrics."""
        self.cache.set(f"portfolio_metrics:{portfolio_id}", metrics, ttl_seconds=ttl_hours * 3600)


# Global cache instance
_cache_instance = None


def get_cache() -> CacheManager:
    """Get or create global cache instance."""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = CacheManager(cache_type="hybrid")
    return _cache_instance
