"""Live coding — implement post_journal_entry.

Webhooks and bank syncs use at-least-once delivery, so the same entry can
arrive twice or concurrently across multiple service instances. Process each
idempotency key ONCE and return the same result on duplicates.

Reject reused keys with a different payload. Only persist/cache completed
results—never poison state on transient errors or invalid entries.

Pragmatic ERP constraints:
- Debits must equal credits (validate before touching storage).
- Prefer Postgres (unique constraints, transactions, leases) over clever
  in-memory tricks when scaling across replicas.
"""

from threading import Event, Lock


class JournalEntry:
    def __init__(
        self,
        credit: int,
        debit: int,
        transaction_hash: str,
        result: dict | None = None,
        errors: BaseException | None = None,
    ):
        self.credit = credit
        self.debit = debit
        self.hash = transaction_hash
        self.done = Event()
        self.result = result
        self.errors = errors

    @staticmethod
    def validate_int(val: int | None) -> int:
        if isinstance(val, bool) or not isinstance(val, int):
            raise ValueError("Value must be an int")

        return val

    @staticmethod
    def build_hash(key: str, cr: int, db: int) -> str:
        return f"{key}-{cr}-{db}"

    @staticmethod
    def validate_str(val: str | None) -> str:
        if isinstance(val, bool) or not isinstance(val, str):
            raise ValueError("Value must be a string")

        if not val.strip():
            raise ValueError("Value cannot be an empty string.")

        return val.strip()


memory: dict[str, JournalEntry] = {}
memory_lock = Lock()


def post_journal_entry(
    idempotency_key: str,
    entry: dict,
    execute_fn,
) -> dict:
    with memory_lock:
        valid_key = JournalEntry.validate_str(idempotency_key)
        (cr, db) = _find_credit_debit(entry)

        hash_key = JournalEntry.build_hash(valid_key, cr, db)

        current = memory.get(valid_key)

        if current is not None:
            if hash_key != current.hash:
                raise ValueError(
                    "Idempotency failure.Repeated key with different payload"
                )
            if current.result is None:
                raise ValueError("Result is None")

            if current.errors is not None:
                raise current.errors

            current.done.wait()
            return current.result

        je = JournalEntry(cr, db, hash_key)
        memory[valid_key] = je

        try:
            result = execute_fn()

            je.result = result
            je.done.set()

            if result is None or not isinstance(result, dict):
                memory.pop(valid_key)

            return result

        except BaseException as err:
            je.errors = err
            je.result = None
            je.done.set()

            memory.pop(valid_key)

            raise err


def _find_credit_debit(entry: dict) -> tuple[int, int]:
    cr_candidate = JournalEntry.validate_str(entry.get("credit"))
    credit = JournalEntry.validate_int(int(cr_candidate))

    db_candidate = JournalEntry.validate_str(entry.get("debit"))
    debit = JournalEntry.validate_int(int(db_candidate))

    if credit != debit:
        raise ValueError("Credit must equal Debit")

    return (credit, debit)
