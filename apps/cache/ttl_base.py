"""Interview exercise: Implement a TTL (Time-To-Live) cache.

Target time: 30-45 minutes.

Implement ``TTLCache`` with a positive capacity, optional default TTL, and the
following behavior:
- ``get(key)`` returns the stored value if present and not expired, or None
  when missing or expired.
- ``put(key, value, ttl=None)`` inserts or replaces a value with an optional
  per-entry TTL (in seconds). If ``ttl`` is None, fall back to ``default_ttl``;
  if both are None, the entry never expires.
- Expired entries must not be returned by ``get(key)`` and must not block new
  insertions when the cache is at capacity.
- Replacing an existing key must not evict another entry.
- Eviction policy at capacity: evict expired entries first, then the oldest /
  least recently used entry (state your choice clearly in a docstring/comment).

Use the standard library only. Inject or use a monotonic clock so tests can
remain deterministic. Add focused tests for expiration, replacement, capacity,
and boundary/invalid TTL values. Metrics and thread safety are follow-up tasks.
"""

from collections.abc import Callable
from typing import Any


class TTLCache:
    def __init__(
        self,
        capacity: int,
        default_ttl: float | None = None,
        clock: Callable[[], float] | None = None,
    ) -> None:
        # TODO: Validate capacity (positive int, not bool) and TTLs,
        # store clock (defaulting to time.monotonic), and initialize storage.
        raise NotImplementedError

    def get(self, key: str) -> Any | None:
        # TODO: Return the value if present and unexpired; purge if expired.
        raise NotImplementedError

    def put(self, key: str, value: Any, ttl: float | None = None) -> None:
        # TODO: Insert or replace value with resolved expiration, purging/evicting
        # as needed without evicting on replacement.
        raise NotImplementedError
