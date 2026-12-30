"""Component 3.4: Redis Caching Layer with transparent In-Memory TTL Fallback.

- Uses real `redis` client (`REDIS_URL`) when installed and reachable.
- Computes deterministic SHA-256 keys from normalized skill + learner options.
- Tracks live hits, misses, writes, errors, and hit rate.
- Falls back cleanly to a thread-safe in-memory TTL store if Redis server is not
  running, while clearly reporting the active backend in UI and telemetry.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import threading
import time
from typing import Any

from config.settings import settings


class RoadmapCache:
    """Cache service supporting Redis primary backend and in-memory TTL fallback."""

    KEY_PREFIX = "pathforge:roadmap:v1:"

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._redis_client: Any | None = None
        self._backend: str = "In-Memory TTL Fallback"
        self._connection_note: str = "Not initialized"
        self._memory_store: dict[str, tuple[float, str]] = {}
        self._stats: dict[str, int] = {"hits": 0, "misses": 0, "writes": 0, "errors": 0}
        self._init_backend()

    def _init_backend(self) -> None:
        if not settings.enable_cache:
            self._backend = "Disabled"
            self._connection_note = "ENABLE_CACHE=false"
            return

        if importlib.util.find_spec("redis") is None:
            self._backend = "In-Memory TTL Fallback"
            self._connection_note = "Python 'redis' package not installed; using in-memory TTL cache."
            return

        try:
            import redis  # type: ignore

            client = redis.Redis.from_url(
                settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=1.5,
                socket_timeout=1.5,
            )
            client.ping()
            self._redis_client = client
            self._backend = "Redis (Connected)"
            self._connection_note = f"Connected to {settings.redis_url}"
        except Exception as exc:
            self._redis_client = None
            self._backend = "In-Memory TTL Fallback"
            self._connection_note = (
                f"Redis unreachable ({type(exc).__name__}); using in-memory TTL cache. "
                "Run `docker compose up -d` for live Redis."
            )

    @property
    def backend_name(self) -> str:
        return self._backend

    def reconnect(self) -> dict[str, Any]:
        """Attempt to reconnect to Redis (useful after starting Redis container)."""
        self._init_backend()
        return self.get_stats()

    def make_key(
        self,
        normalized_skill: str,
        current_level: str = "Beginner",
        weekly_hours: int = 6,
        goal_note: str = "",
        mode: str = "auto",
    ) -> str:
        payload = json.dumps(
            {
                "skill": normalized_skill.strip().lower(),
                "level": current_level.strip().lower(),
                "hours": int(weekly_hours),
                "goal": goal_note.strip().lower(),
                "mode": mode.strip().lower(),
            },
            sort_keys=True,
        )
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:20]
        return f"{self.KEY_PREFIX}{digest}"

    def _evict_expired_memory(self) -> None:
        now = time.time()
        expired = [k for k, (exp, _) in self._memory_store.items() if exp <= now]
        for key in expired:
            self._memory_store.pop(key, None)

    def get(self, key: str) -> dict[str, Any] | None:
        if not settings.enable_cache:
            return None

        if self._redis_client is not None:
            try:
                raw = self._redis_client.get(key)
                if raw is None:
                    with self._lock:
                        self._stats["misses"] += 1
                    return None
                with self._lock:
                    self._stats["hits"] += 1
                return json.loads(raw)
            except Exception:
                with self._lock:
                    self._stats["errors"] += 1
                return None

        with self._lock:
            self._evict_expired_memory()
            entry = self._memory_store.get(key)
            if entry is None:
                self._stats["misses"] += 1
                return None
            _, raw = entry
            self._stats["hits"] += 1
            return json.loads(raw)

    def set(self, key: str, value: dict[str, Any], ttl_seconds: int | None = None) -> bool:
        if not settings.enable_cache:
            return False

        ttl = settings.cache_ttl_seconds if ttl_seconds is None else ttl_seconds
        serialized = json.dumps(value, ensure_ascii=False)

        if self._redis_client is not None:
            try:
                self._redis_client.setex(key, ttl, serialized)
                with self._lock:
                    self._stats["writes"] += 1
                return True
            except Exception:
                with self._lock:
                    self._stats["errors"] += 1
                return False

        with self._lock:
            self._evict_expired_memory()
            self._memory_store[key] = (time.time() + ttl, serialized)
            self._stats["writes"] += 1
        return True

    def list_keys(self, limit: int = 25) -> list[dict[str, Any]]:
        """List active cached roadmap entries for observability dashboard."""
        items: list[dict[str, Any]] = []
        if self._redis_client is not None:
            try:
                keys = list(self._redis_client.scan_iter(match=f"{self.KEY_PREFIX}*", count=limit))
                for key in keys[:limit]:
                    ttl = self._redis_client.ttl(key)
                    raw = self._redis_client.get(key)
                    skill = "-"
                    route = "-"
                    if raw:
                        data = json.loads(raw)
                        skill = data.get("normalized_skill", "-")
                        route = (data.get("ticket") or {}).get("route_taken", "-")
                    items.append({"key": key, "skill": skill, "route": route, "ttl_seconds": ttl})
            except Exception:
                return items
            return items

        with self._lock:
            self._evict_expired_memory()
            now = time.time()
            for key, (exp, raw) in list(self._memory_store.items())[:limit]:
                data = json.loads(raw)
                items.append(
                    {
                        "key": key,
                        "skill": data.get("normalized_skill", "-"),
                        "route": (data.get("ticket") or {}).get("route_taken", "-"),
                        "ttl_seconds": max(0, int(exp - now)),
                    }
                )
        return items

    def flush(self) -> int:
        """Clear only PathForge cache keys (safe on shared Redis instances)."""
        removed = 0
        if self._redis_client is not None:
            try:
                keys = list(self._redis_client.scan_iter(match=f"{self.KEY_PREFIX}*"))
                if keys:
                    removed = int(self._redis_client.delete(*keys))
            except Exception:
                with self._lock:
                    self._stats["errors"] += 1
                return 0
        else:
            with self._lock:
                removed = len(self._memory_store)
                self._memory_store.clear()
        return removed

    def get_stats(self) -> dict[str, Any]:
        with self._lock:
            hits = self._stats["hits"]
            misses = self._stats["misses"]
            writes = self._stats["writes"]
            errors = self._stats["errors"]
        total = hits + misses
        hit_rate = round((hits / total) * 100, 1) if total > 0 else 0.0
        cached_keys = len(self.list_keys(limit=200))
        return {
            "backend": self._backend,
            "connection_note": self._connection_note,
            "enabled": settings.enable_cache,
            "ttl_seconds": settings.cache_ttl_seconds,
            "hits": hits,
            "misses": misses,
            "writes": writes,
            "errors": errors,
            "hit_rate_pct": hit_rate,
            "cached_keys": cached_keys,
        }


roadmap_cache = RoadmapCache()
