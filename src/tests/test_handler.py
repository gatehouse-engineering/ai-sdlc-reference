import pytest

from transfers.handler import IdempotencyConflict, TransferHandler


def test_replay_returns_original_transfer():
    handler = TransferHandler()
    with pytest.raises(ValueError):
        handler.create_transfer("", "acct_a", "acct_b", 5_000)  # AC-1

    first = handler.create_transfer("key-123", "acct_a", "acct_b", 5_000)
    retry = handler.create_transfer("key-123", "acct_a", "acct_b", 5_000)

    assert retry.transfer_id == first.transfer_id  # AC-2
    assert first.replayed is False and retry.replayed is True


def test_key_reuse_with_different_payload_conflicts():
    handler = TransferHandler()
    handler.create_transfer("key-456", "acct_a", "acct_b", 5_000)

    with pytest.raises(IdempotencyConflict):  # AC-3
        handler.create_transfer("key-456", "acct_a", "acct_b", 9_999)
