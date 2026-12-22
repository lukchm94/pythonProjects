"""Beginner exercise: Ignore duplicate events and retry failures.

Target time: 20-30 minutes.

Implement ``process_event_once`` for a single-threaded, in-memory event
handler.

Requirements:
- If ``event_id`` is already in ``MEMORY``, return False without
  running ``action``.
- Otherwise, run ``action``. After it succeeds, add ``event_id`` to
  ``MEMORY`` and return True.
- If ``action`` raises, propagate the exception and do not mark the event as
  processed, so a later call can retry it.

Use the standard library only. Add focused tests for duplicate suppression,
successful processing, and failure followed by retry. This exercise does not
provide persistence, concurrency, or exactly-once guarantees for external
side effects.
"""

import unittest
from collections.abc import Callable
from typing import Final


class Item:
    event_id: str
    action: Callable[[], None]

    def __init__(self, key: str, action: Callable[[], None]):
        if key is None:
            raise ValueError("Idemporency key must not be None")

        self.event_id = key
        self.action = action


MEMORY: Final[dict[str, Item]] = {}


def process_event_once(
    event_id: str,
    action: Callable[[], None],
) -> bool:

    if event_id in MEMORY:
        print(f"Event: {event_id} already processed. Skipping")
        return False

    try:
        action()
        print(f"Len of MEMORY: {len(MEMORY)}")

        MEMORY[event_id] = Item(event_id, action)
        print(f"Len of MEMORY: {len(MEMORY)}. Added: {event_id}")

        return True

    except ValueError:
        print(f"Action failed not adding event: {event_id} to memory")
        return False


def action() -> None:
    print("action")


def raise_error() -> None:
    raise ValueError("Value error")


class TestProcessEventOnce(unittest.TestCase):
    def setUp(self) -> None:
        MEMORY.clear()
        self.calls = 0

    def _action(self) -> None:
        self.calls += 1

    def _reset_calls(self) -> None:
        self.calls = 0

    def test_process_event_once_empty_set(self):
        self._reset_calls()
        res = process_event_once("abc", self._action)
        self.assertTrue(res)
        self.assertEqual(self.calls, 1)
        self.assertTrue("abc" in MEMORY.keys())

    def test_process_event_once_not_duplicated(self):
        self._reset_calls()
        res = process_event_once("def", self._action)
        self.assertTrue(res)
        self.assertEqual(self.calls, 1)
        self.assertTrue("def" in MEMORY.keys())

    def test_process_event_once_event_already_processed(self):
        self._reset_calls()
        process_event_once("abc", self._action)

        res = process_event_once("abc", self._action)
        self.assertFalse(res)
        self.assertEqual(self.calls, 1)

    def test_process_event_raises_if_action_raises(self):
        self._reset_calls()

        res = process_event_once("xyz", raise_error)
        self.assertFalse(res)
        self.assertEqual(self.calls, 0)
        self.assertFalse("xyz" in MEMORY.keys())

        res_action = process_event_once("xyz", self._action)
        self.assertTrue(res_action)
        self.assertTrue("xyz" in MEMORY.keys())
        self.assertEqual(self.calls, 1)


if __name__ == "__main__":
    process_event_once("ABC", action)
    process_event_once("ABC", action)
    process_event_once("ADBC", raise_error)
    process_event_once("ADBC", action)

    print("\n\n------ RUNNING TESTS -------\n\n")
    unittest.main()
