"""Transfer creation with idempotency-key support (spec 001)."""
import uuid
from dataclasses import dataclass, replace


class IdempotencyConflict(Exception):
    """Raised when an idempotency key is reused with a different payload."""


@dataclass(frozen=True)
class TransferResult:
    transfer_id: str
    status: str
    replayed: bool = False


class TransferHandler:
    def __init__(self):
        self._by_key = {}  # idempotency_key -> (payload_fingerprint, TransferResult)

    def create_transfer(self, idempotency_key, source, destination, amount_cents):
        if not idempotency_key:
            raise ValueError("idempotency_key is required")
        if not isinstance(amount_cents, int) or amount_cents <= 0:
            raise ValueError("amount_cents must be a positive integer")

        fingerprint = (source, destination, amount_cents)
        if idempotency_key in self._by_key:
            prior_fingerprint, prior = self._by_key[idempotency_key]
            if prior_fingerprint != fingerprint:
                raise IdempotencyConflict(f"key {idempotency_key!r} reused with a different payload")
            return replace(prior, replayed=True)

        result = TransferResult(transfer_id=f"tr_{uuid.uuid4().hex[:12]}", status="accepted")
        self._by_key[idempotency_key] = (fingerprint, result)
        return result
