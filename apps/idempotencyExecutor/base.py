"""Interview exercise: Replay successful results for duplicate requests.

Target time: 30-45 minutes.

Implement ``IdempotencyExecutor.execute(key, operation)`` as an in-memory
helper for synchronous operations.

Requirements:
- The first call for a non-empty string key runs ``operation`` and stores its
  successful result.
- Later calls with the same key return the stored result without running
  their operation.
- If an operation raises, do not store a result; a later call may retry it.
- Reject empty or non-string keys with ``ValueError``.

This exercise is single-threaded and does not provide persistence or atomicity
for external side effects. Add focused tests for replay, failure and retry,
and invalid keys.
"""

from collections.abc import Callable
from random import randint
from typing import Any


class RandomService:
    def main(self) -> int:
        result = randint(0, 1000)
        print(f"result {result}")
        return result

    def with_error(self) -> int:
        msg = "Error to test raise"
        print(msg)
        raise ValueError(msg)


class IdempotencyExecutor:
    cache: dict[str, Any]

    def __init__(self):
        self.cache = {}

    def execute(self, key: str, operation: Callable[[], Any]) -> Any:
        self._validate_key(key)

        if self._key_in_cache(key):
            return self.cache.get(key)

        result: Any = operation()
        self.cache[key] = result
        return result

    def _validate_key(self, key: str) -> None:
        if key is None:
            raise ValueError("Key must not be None")

        if not isinstance(key, str):
            raise ValueError("Key must be a str")

        normalised_key = key.replace(" ", "")
        if normalised_key == "":
            raise ValueError("Key cannot be an empy string")

    def _key_in_cache(self, key: str) -> bool:
        return key in self.cache


if __name__ == "__main__":
    err = "ValueError"
    service = RandomService()
    executor = IdempotencyExecutor()

    res1 = executor.execute("abc", service.main)
    res2 = executor.execute("abc", service.main)

    try:
        res3 = executor.execute("", service.main)
    except ValueError:
        res3 = err

    try:
        res4 = executor.execute("def", service.with_error)
    except ValueError:
        res4 = err

    res5 = executor.execute("def", service.main)

    print(f"1. {res1}\n2. {res2}\n3. {res3}\n4. {res4}\n5. {res5}")
