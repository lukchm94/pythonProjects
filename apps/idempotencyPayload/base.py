"""Interview exercise: Detect conflicting idempotency-key reuse.

Target time: 30-45 minutes.

Implement ``IdempotencyExecutor.execute(key, payload, operation)`` for
synchronous operations with string payloads.

Requirements:
- The first call for a non-empty string key runs ``operation(payload)`` and
  stores the payload and successful result.
- A later call with the same key and payload returns the stored result without
  running its operation.
- Reusing a key with a different payload raises ``IdempotencyConflictError``
  and does not run the operation.
- If an operation raises, do not store a result; a later call may retry it.
- Reject empty or non-string keys with ``ValueError``.

This exercise is single-threaded and in-memory. Add focused tests for replay,
payload conflicts, failure and retry, and invalid keys.
"""

from collections.abc import Callable
from enum import Enum
from typing import TypeVar

R = TypeVar("R")


class OperationResult:
    success: bool
    payload: str

    def __init__(self, success: bool, payload: str):
        self.success: bool = success
        self.payload: str = payload


class OperationService:
    def success(self, payload: str) -> OperationResult:
        return OperationResult(True, payload)

    def fail(self, payload: str) -> OperationResult:
        return OperationResult(False, payload)

    def error(self, payload: str) -> OperationResult:
        raise ValueError(str)


class IdempotencyConflictError(ValueError):
    """Raised when a key is reused with a different payload."""


class EmptyStrValueError(ValueError):
    """Raised for empty string for required const"""

    def __init__(self, val_name: str, msg: str = "Value cannot be empty or missing"):
        msg = f"Validating field: {val_name}. {msg}"
        super().__init__(msg)


class StrValueNames(Enum):
    KEY = "keyt"
    PAYLOAD = "payload"


class IdempotencyExecutor:
    cache: dict[str, OperationResult]
    failed_processed: str = "Error while processing payload. Please retry"

    def __init__(self):
        self.cache = {}

    def execute(
        self, key: str, payload: str, operation: Callable[[str], OperationResult]
    ) -> str:
        to_validate = [(StrValueNames.KEY, key), (StrValueNames.PAYLOAD, payload)]

        for name, value in to_validate:
            self._validate_str(value, name.value)

        if self._is_key_in_cache(key):
            return self._process_seen_key(key, payload)

        return self._process_new_key(key, payload, operation)

    def _validate_str(self, value: str | None, value_name: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise EmptyStrValueError(value_name)

    def _is_key_in_cache(self, key: str) -> bool:
        return key in self.cache

    def _process_seen_key(self, key: str, payload: str) -> str:
        cache_value: OperationResult | None = self.cache.get(key)
        if cache_value is None:
            raise EmptyStrValueError(StrValueNames.PAYLOAD.value)

        if not cache_value.success or cache_value.payload != payload:
            raise IdempotencyConflictError()

        return cache_value.payload

    def _process_new_key(
        self, key: str, payload: str, operation: Callable[[str], OperationResult]
    ) -> str:
        try:
            result = operation(payload)

            if not result.success:
                print("failed")
                return self.failed_processed

            print("success")
            self.cache[key] = result
            return result.payload

        except Exception as err:
            print("raised error skipping")
            return str(err)
