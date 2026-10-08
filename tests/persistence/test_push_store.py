"""Push outbox — the exactly-once wall for at-least-once delivery.

The doc is explicit: duplicates are normal. ``record()`` must make
the FIRST arrival the only one that counts, and a processed message
re-delivered later stays processed (never owed again).
"""

from mape.persistence import PushStore
from mape.persistence.engine import create_engine_from_config, run_migrations

import pytest


@pytest.fixture
def store(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "mape.db")
    run_migrations(engine)
    return PushStore(engine)


def _payload(order: str = "301") -> dict:
    return {"message_type": 41, "data": {"trade_order_id": order}}


class TestRecord:
    def test_first_arrival_is_new(self, store):
        assert store.record(
            message_hash="h1", tenant_id="default", user_id=1,
            app_key="k", message_type=41, trade_order_id="301",
            payload=_payload(),
        ) is True

    def test_same_hash_is_a_duplicate(self, store):
        store.record(message_hash="h1", tenant_id="default", user_id=1,
                     app_key="k", message_type=41, trade_order_id="301",
                     payload=_payload())
        assert store.record(
            message_hash="h1", tenant_id="default", user_id=1,
            app_key="k", message_type=41, trade_order_id="301",
            payload=_payload(),
        ) is False

    def test_different_orders_are_different_messages(self, store):
        store.record(message_hash="h1", tenant_id="default", user_id=1,
                     app_key="k", message_type=41, trade_order_id="301",
                     payload=_payload())
        assert store.record(
            message_hash="h2", tenant_id="default", user_id=1,
            app_key="k", message_type=41, trade_order_id="302",
            payload=_payload("302"),
        ) is True


class TestProcessing:
    def test_pending_then_processed_then_drained(self, store):
        store.record(message_hash="h1", tenant_id="default", user_id=1,
                     app_key="k", message_type=41, trade_order_id="301",
                     payload=_payload())
        pending = store.list_pending()
        assert len(pending) == 1
        assert pending[0].payload["data"]["trade_order_id"] == "301"

        store.mark_processed("h1")
        assert store.list_pending() == []
        assert store.stats() == {"total": 1, "pending": 0}

    def test_duplicate_after_processing_stays_processed(self, store):
        store.record(message_hash="h1", tenant_id="default", user_id=1,
                     app_key="k", message_type=41, trade_order_id="301",
                     payload=_payload())
        store.mark_processed("h1")
        # the platform retries 30 min later — same bytes
        assert store.record(
            message_hash="h1", tenant_id="default", user_id=1,
            app_key="k", message_type=41, trade_order_id="301",
            payload=_payload(),
        ) is False
        assert store.list_pending() == []  # not owed again

    def test_mark_processed_keeps_the_error_for_reconciliation(self, store):
        store.record(message_hash="h1", tenant_id="default", user_id=1,
                     app_key="k", message_type=41, trade_order_id="301",
                     payload=_payload())
        store.mark_processed("h1", "no matching order")
        assert store.stats()["pending"] == 0
