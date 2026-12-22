"""Interview exercise: Implement a basic LRU cache.

Target time: 30-45 minutes.

Implement ``LRUCache`` with a positive capacity and the following behavior:
- ``get(key)`` returns the stored value, or None when the key is missing.
- A successful ``get`` makes the key most recently used.
- ``put(key, value)`` inserts or replaces a value.
- If inserting a new key at capacity, evict the least recently used key.
- Replacing an existing key must not evict another entry.

Use the standard library only. Add focused tests for lookup, replacement,
recency, and capacity. TTL, metrics, and thread safety are follow-up tasks.
"""

from datetime import datetime
from typing import Any


class Item:
    value: Any
    readAt: datetime

    def __init__(self, val: Any, ts: datetime):
        self.value = val
        self.readAt = ts


class LRUCache:
    capacity: int
    data: dict[str, Item]

    def __init__(self, capacity: int = 10) -> None:
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValueError(f"Capacity must be postive integer. Receivied: {capacity}")

        self.capacity = capacity
        self.data = {}

    def get(self, key: str) -> Any | None:
        item: Item | None = self.__find_by_key(key)
        if item is None:
            return item

        item.readAt = datetime.now()
        print(f"\n\nUpdated the {key} with last read at: {item.readAt}\n\n")
        return item.value

    def put(self, key: str, value: Any) -> None:
        if self.__capacity_reached():
            self.__remove_oldest_item()

        item_exists: Item | None = self.__find_by_key(key)

        if item_exists is not None:
            print(f"Item already exists. Updating {key}")

        self.data[key] = Item(value, datetime.now())

    def __find_by_key(self, key: str) -> Item | None:
        return self.data.get(key)

    def __capacity_reached(self) -> bool:
        return len(self.data) >= self.capacity

    def __remove_oldest_item(self) -> None:
        print(f"Capacity reached. Items: {len(self.data)}, capacity: {self.capacity}")
        oldest_seen = datetime.now()
        key_to_delete: str = ""

        for key, item in self.data.items():
            if item.readAt <= oldest_seen:
                key_to_delete = key
                oldest_seen = item.readAt

        print(f"removing: {key_to_delete}")
        del self.data[key_to_delete]


if __name__ == "__main__":
    cache = LRUCache()

    for i in range(20):
        key = f"test_{i}"
        val = f"value_test_{i}"

        cache.put(key, val)

        print(f"Reading cache for {key} value: {cache.get(key)}")

    cache.put("sth", "anything")
    cache.put("sth", "nothing")

    print(cache.get("sth"))

    print(len(cache.data))
