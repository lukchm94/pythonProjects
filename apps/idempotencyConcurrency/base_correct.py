import threading
from collections.abc import Callable
from typing import Generic, TypeVar

R = TypeVar("R")


class IdempotencyConflictError(ValueError):
    """Raised when a key is reused with a different payload."""


class _Entry(Generic[R]):
    def __init__(self, payload: str) -> None:
        self.payload = payload
        self.done = threading.Event()
        self.result: R | None = None
        self.error: BaseException | None = None
        self.has_error = False


class ConcurrentIdempotencyExecutor(Generic[R]):
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._entries: dict[str, _Entry[R]] = {}

    def execute(self, key: str, payload: str, operation: Callable[[str], R]) -> R:
        valid_key = _validate_non_empty_str(key, "key")
        valid_payload = _validate_non_empty_str(payload, "payload")

        with self._lock:
            entry = self._entries.get(valid_key)
            if entry is not None:
                if entry.payload != valid_payload:
                    raise IdempotencyConflictError(
                        f"Payload mismatch for idempotency key {valid_key!r}."
                    )
                is_owner = False
            else:
                entry = _Entry(payload=valid_payload)
                self._entries[valid_key] = entry
                is_owner = True

        if not is_owner:
            entry.done.wait()
            if entry.has_error:
                assert entry.error is not None
                raise entry.error
            return entry.result  # type: ignore[return-value]

        try:
            result = operation(valid_payload)
        except BaseException as exc:
            with self._lock:
                entry.error = exc
                entry.has_error = True
                if self._entries.get(valid_key) is entry:
                    del self._entries[valid_key]
                entry.done.set()
            raise

        with self._lock:
            entry.result = result
            entry.done.set()
        return result


def _validate_non_empty_str(value: object, field_name: str) -> str:
    if isinstance(value, bool) or not isinstance(value, str):
        raise ValueError(f"{field_name} must be a non-empty string.")
    if not value.strip():
        raise ValueError(f"{field_name} cannot be empty or whitespace.")
    return value
