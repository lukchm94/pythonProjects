"""Interview exercise: Handle concurrent duplicate requests safely.

Target time: 45-60 minutes.

Implement ``ConcurrentIdempotencyExecutor.execute(key, payload, operation)``
for synchronous operations with string payloads.

Requirements:
- The first call for a non-empty string key runs ``operation(payload)`` and
  stores its successful result.
- Concurrent calls with the same key and payload wait for that operation and
  receive its successful result without running their own operation.
- Reusing a key with a different payload raises ``IdempotencyConflictError``,
  including while the first operation is still running.
- If an operation raises, calls already waiting for it receive its failure;
  remove the failed entry so a later call can retry.
- Different keys must be able to run their operations concurrently.
- Reject empty or non-string keys with ``ValueError``.

Use only the standard library. Add deterministic tests for duplicate calls,
payload conflicts, failure and retry, and parallel calls with different keys.
Do not use arbitrary sleeps in concurrency tests.
"""

from collections.abc import Callable
from typing import TypeVar

R = TypeVar("R")


class IdempotencyConflictError(ValueError):
    """Raised when a key is reused with a different payload."""


class Operation[R]:
    processing_lock: bool
    completed: bool
    result: R | None
    payload: str

    def __init__(self, lock: bool, completed: bool, res: R | None, payload: str):
        self.processing_lock = self._validate_bool(lock)
        self.completed = self._validate_bool(completed)
        self.result = res
        self.payload = _utils_validate_str(payload)

    def _validate_bool(self, value: bool | None) -> bool:
        if not isinstance(value, bool):
            raise ValueError("Value must be a boolean")

        return value


class ConcurrentIdempotencyExecutor[R]:
    cache: dict[str, Operation]

    def __init__(self):
        self.cache = {}

    def execute(self, key: str, payload: str, operation: Callable[[str], R]) -> R:

        valid_key = _utils_validate_str(key)
        valid_payload = _utils_validate_str(payload)

        if self._is_key_used(valid_key):
            current = self.cache.get(valid_key)

            if (
                current is not None
                and current.payload is not None
                and payload != current.payload
            ):
                raise IdempotencyConflictError()

            concurent_result = self._wait_for_concurent_to_finish(valid_key, current)
            if concurent_result:
                return concurent_result
            raise ValueError

        res = self._process_new_key(valid_key, valid_payload, operation)

        if res:
            return res

        raise ValueError()

    def _is_key_used(self, key: str) -> bool:
        if key not in self.cache:
            return False

        current = self.cache.get(key)
        if current is not None and (not current.processing_lock or current.completed):
            return False

        return True

    def _lock_key(self, key: str, payload: str) -> None:
        self.cache[key] = Operation(True, False, None, payload)

    def _process_new_key(
        self, key: str, payload: str, operation: Callable[[str], R]
    ) -> R | None:
        self._lock_key(key, payload)

        try:
            res = operation(payload)

            if res:
                success_operation = Operation(False, True, res, payload)
                self.cache[key] = success_operation
                return res

            self.cache.pop(key)

            return res

        except Exception:
            self.cache.pop(key)

            return None

    def _wait_for_concurent_to_finish(
        self, key: str, current: Operation | None
    ) -> R | None:
        if not current:
            return None

        processing: bool = current.processing_lock

        while processing:
            item = self.cache.get(key)

            if item is not None and item.completed:
                processing = False
                return item.result

        return current.result


def _utils_validate_str(val: str | None) -> str:
    if not isinstance(val, str) or val is None:
        raise ValueError("Value must be string")

    normalised = val.strip()

    if len(normalised) == 0:
        raise ValueError("Cannot process empty string")

    return normalised
