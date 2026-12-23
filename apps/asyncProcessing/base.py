"""Live coding — implement process_request.

Duplicates can arrive (at-least-once delivery): the client retries, or the
same webhook is delivered more than once. Process each request ONCE.
A duplicate with the same key must return the same result, not re-run the work.

You choose the storage. Assume this runs on multiple service instances.
"""

from asyncio import Event
from collections.abc import Awaitable, Callable

# from threading import Event
from typing import Any

Payload = dict[str, Any]
Handler = Callable[[Payload], Awaitable[Any]]


class Request:
    def __init__(
        self,
        payload: Payload,
        completed: bool = False,
        errors: BaseException | None = None,
    ):
        self.payload = payload
        self.processing = Event()
        self.completed = completed
        self.errors = errors


# Representing the shared cache or memory
CACHE: dict[str, Request] = {}


async def handler(payload: Payload) -> Any:
    # Stand-in for the real side effect (charge a card, credit a balance, etc.).
    # It must run at most once per idempotency key.
    print("processing ...")
    return {"ok": True, "payload": payload}


async def process_request(
    idempotency_key: str,
    payload: Payload,
    *,
    operation: Handler = handler,
) -> Any:

    req = CACHE.get(idempotency_key)
    if req is None:
        try:
            item = Request({idempotency_key: None}, False)
            CACHE[idempotency_key] = item

            result = await operation(payload)

            item.payload = {idempotency_key: result}
            item.completed = True
            item.processing.set()

            CACHE[idempotency_key] = item

            return item.payload.get(idempotency_key)

        except Exception as err:
            item.completed = False
            item.errors = err
            item.processing.set()
            CACHE.pop(idempotency_key)

            raise err

    await req.processing.wait()

    if req.errors is not None:
        raise req.errors

    return req.payload.get(idempotency_key)


async def main() -> None:
    a = await process_request("abc-123", {"amount": 100})
    b = await process_request(
        "abc-123", {"amount": 100}
    )  # duplicate — should NOT run handler again
    print(a, b)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
