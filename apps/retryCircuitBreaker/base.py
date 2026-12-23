"""Interview exercise: Add retry behavior to a synchronous function.

Target time: 30-45 minutes.

Implement ``retry`` as a decorator factory.

Requirements:
- Accept ``max_retries`` as the number of additional attempts after the first.
- Retry only the configured exception types.
- Propagate the final exception when attempts are exhausted.
- Do not retry exceptions outside the configured exception types.
- Preserve the wrapped function's metadata.

Keep this version synchronous and without delays. Circuit breaking, async
support, and concurrent state coordination are follow-ups.
"""

from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def retry(
    *,
    max_retries: int,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[F], F]:

    def decorator(func):
        _validate(max_retries, exceptions)

        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while True:
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    if attempt >= max_retries:
                        raise

                    attempt += 1

        return wrapper

    return decorator


def _validate(
    max_retries: int,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> None:
    if (
        isinstance(max_retries, bool)
        or not isinstance(max_retries, int)
        or max_retries < 0
    ):
        raise ValueError(f"`max_retries` must be >= 0. Received: {max_retries}.")

    if exceptions is None or not isinstance(exceptions, tuple) or len(exceptions) == 0:
        raise ValueError("exceptions cannot be empty")

    for e in exceptions:
        _validate_exceptions(e)


def _validate_exceptions(e: type[Exception]):
    if not isinstance(e, type) or not issubclass(e, Exception):
        raise ValueError("Provided expection list must be a valid exception.")
