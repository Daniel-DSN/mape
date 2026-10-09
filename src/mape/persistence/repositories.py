"""Repository implementations — the core's protocols, backed by SQLAlchemy.

Each class implements a Protocol from ``core.contracts``:
- SqliteProductRepository → ProductRepository
- SqliteOrderRepository   → OrderRepository
- SqlitePostingRepository → PostingRepository

They are named "Sqlite*" for clarity today, but the SAME code works
on PostgreSQL (SQLAlchemy handles the dialect). When you migrate, you
rename to PostgresProductRepository or just DatabaseProductRepository.

The ``_connection`` attribute is the GLUE between a repository and the
Unit of Work: a repo without a connection opens its own (and commits on
every write — the standalone mode); a repo whose ``_connection`` is set
(risen by the UoW's ``adopt``) runs every read and write on that shared
connection and NEVER closes or commits it — the UoW owns the boundary.
Setting ``_connection`` on a repo never explodes: it is a plain
attribute, restored to its previous value when the UoW exits.
"""

from __future__ import annotations

import json
from contextlib import contextmanager
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from ..core.contracts import StoredOrder, StoredPosting, StoredProduct


@contextmanager
def _reuse(connection: Connection):
    """Borrow the UoW's connection: use it, never close, never commit.

    Reads and writes land on the shared transaction; the commit (or the
    rollback) is the Unit of Work's decision, not the repository's.
    """
    yield connection


class _BaseRepo:
    """Base para todos os repos: resolve a conexão (UoW) ou uma nova.

    The contract is one attribute: ``_connection``.
    - ``None`` (default): every operation opens and closes its own
      connection/transaction from ``self._engine`` — standalone mode.
    - a ``Connection`` (set by the Unit of Work, or at construction):
      every operation runs on it — adopted mode. The repo accepts its
      own connection without exploding: reads and writes just borrow it.
    """

    _engine: Engine
    _tenant_id: str | None
    _connection: Connection | None

    def _connect(self):
        """Reads: conexão vigente da UoW ou uma nova — banco puro."""
        if getattr(self, "_connection", None) is not None:
            return _reuse(self._connection)
        return self._engine.connect()

    def _begin(self):
        """Escritas: mesma regra — conexão externa vira da UoW."""
        if getattr(self, "_connection", None) is not None:
            return _reuse(self._connection)
        return self._engine.begin()



class SqliteProductRepository(_BaseRepo):
    """Implements ProductRepository — store and find products.

    tenant_id: when set, every query is scoped to that tenant (API
    mode). None = unfiltered (local CLI mode).
    """

    def __init__(
        self,
        engine: Engine,
        tenant_id: str | None = None,
        connection: Connection | None = None,
    ) -> None:
        """The optional connection is how the Unit of Work adopts this repo."""
        self._engine = engine
        self._tenant_id = tenant_id
        self._connection = connection

    @property
    def _tenant_filter(self) -> str:
        return " AND tenant_id = :tenant_id" if self._tenant_id else ""

    def _scope(self) -> dict:
        return {"tenant_id": self._tenant_id} if self._tenant_id else {}

    def save(self, product: StoredProduct) -> None:
        with self._begin() as conn:
            conn.execute(text("""
                INSERT INTO products (sku, title, description, category_id,
                    dimensions, unit_cost_cents, channel, stage, stage_before_quarantine,
                    suggested_price_cents, images_json, keywords_json, tenant_id)
                VALUES (:sku, :title, :description, :category_id,
                    :dimensions, :unit_cost_cents, :channel, :stage, :stage_before_quarantine,
                    :suggested_price_cents, :images_json, :keywords_json, :tenant_id)
                ON CONFLICT(tenant_id, sku) DO UPDATE SET
                    title=:title, description=:description, category_id=:category_id,
                    dimensions=:dimensions, unit_cost_cents=:unit_cost_cents,
                    channel=:channel, stage=:stage, stage_before_quarantine=:stage_before_quarantine,
                    suggested_price_cents=:suggested_price_cents, images_json=:images_json, keywords_json=:keywords_json
            """), {
                "sku": product.sku,
                "tenant_id": self._tenant_id or "default",
                "title": product.title,
                "description": product.description,
                "category_id": product.category_id,
                "dimensions": product.dimensions,
                "unit_cost_cents": product.unit_cost_cents,
                "channel": product.channel,
                "stage": product.stage,
                "stage_before_quarantine": product.stage_before_quarantine,
                "suggested_price_cents": product.suggested_price_cents,
                "images_json": json.dumps(list(product.images)),
                "keywords_json": json.dumps(list(product.keywords)),
            })

    def find_by_sku(self, sku: str) -> StoredProduct | None:
        with self._connect() as conn:
            row = conn.execute(
                text("SELECT * FROM products WHERE sku = :sku" + self._tenant_filter),
                {"sku": sku, **self._scope()},
            ).mappings().first()
        return self._to_product(row) if row else None

    def find_by_stage(self, stage: str) -> list[StoredProduct]:
        with self._connect() as conn:
            rows = conn.execute(
                text("SELECT * FROM products WHERE stage = :stage"
                     + self._tenant_filter + " ORDER BY sku"),
                {"stage": stage, **self._scope()},
            ).mappings().all()
        return [self._to_product(r) for r in rows]

    def list_all(self) -> list[StoredProduct]:
        with self._connect() as conn:
            rows = conn.execute(
                text("SELECT * FROM products WHERE 1=1"
                     + self._tenant_filter + " ORDER BY sku"),
                self._scope(),
            ).mappings().all()
        return [self._to_product(r) for r in rows]

    @staticmethod
    def _to_product(row) -> StoredProduct:
        return StoredProduct(
            sku=row["sku"],
            title=row["title"] or "",
            description=row["description"] or "",
            category_id=row["category_id"] or "",
            dimensions=row["dimensions"] or "",
            unit_cost_cents=row["unit_cost_cents"] or 0,
            channel=row["channel"] or "",
            stage=row["stage"] or "",
            stage_before_quarantine=row.get("stage_before_quarantine") or "",
            suggested_price_cents=row.get("suggested_price_cents") or 0,
            images=tuple(json.loads(row["images_json"] or "[]")),
            keywords=tuple(json.loads(row["keywords_json"] or "[]")),
        )


class SqliteOrderRepository(_BaseRepo):
    """Implements OrderRepository — store and find orders."""

    def __init__(
        self,
        engine: Engine,
        tenant_id: str | None = None,
        connection: Connection | None = None,
    ) -> None:
        """The optional connection is how the Unit of Work adopts this repo."""
        self._engine = engine
        self._tenant_id = tenant_id
        self._connection = connection

    @property
    def _tenant_filter(self) -> str:
        return " AND tenant_id = :tenant_id" if self._tenant_id else ""

    def _scope(self) -> dict:
        return {"tenant_id": self._tenant_id} if self._tenant_id else {}

    def save(self, order: StoredOrder) -> None:
        with self._begin() as conn:
            conn.execute(text("""
                INSERT INTO orders (external_order_id, channel, sku, quantity,
                    unit_price_cents, commission_cents, buyer_paid_shipping_cents,
                    verdict, real_margin_cents, fraud_flagged, tenant_id,
                    sku_id, destination_country, destination_currency,
                    supplier_name, supplier_order_id, supplier_cost_cents,
                    freight_cents, logistics_code,
                    landed_cost_cents, realized_margin_cents,
                    issue_status, frozen_status, fund_status,
                    fulfillment_state, payment_state,
                    tracking_number, tracking_carrier, tracking_status, tracked_at,
                    fx_rate, fx_fee_cents, transfer_fee_cents, import_charges_cents)
                VALUES (:external_order_id, :channel, :sku, :quantity,
                    :unit_price_cents, :commission_cents, :buyer_paid_shipping_cents,
                    :verdict, :real_margin_cents, :fraud_flagged, :tenant_id,
                    :sku_id, :destination_country, :destination_currency,
                    :supplier_name, :supplier_order_id, :supplier_cost_cents,
                    :freight_cents, :logistics_code,
                    :landed_cost_cents, :realized_margin_cents,
                    :issue_status, :frozen_status, :fund_status,
                    :fulfillment_state, :payment_state,
                    :tracking_number, :tracking_carrier, :tracking_status, :tracked_at,
                    :fx_rate, :fx_fee_cents, :transfer_fee_cents, :import_charges_cents)
                ON CONFLICT(external_order_id) DO UPDATE SET
                    verdict=:verdict, real_margin_cents=:real_margin_cents,
                    sku_id=:sku_id,
                    destination_country=:destination_country,
                    destination_currency=:destination_currency,
                    supplier_name=:supplier_name,
                    supplier_order_id=:supplier_order_id,
                    supplier_cost_cents=:supplier_cost_cents,
                    freight_cents=:freight_cents,
                    logistics_code=:logistics_code,
                    landed_cost_cents=:landed_cost_cents,
                    realized_margin_cents=:realized_margin_cents,
                    issue_status=:issue_status,
                    frozen_status=:frozen_status,
                    fund_status=:fund_status,
                    fulfillment_state=:fulfillment_state,
                    payment_state=:payment_state,
                    tracking_number=:tracking_number,
                    tracking_carrier=:tracking_carrier,
                    tracking_status=:tracking_status,
                    tracked_at=:tracked_at,
                    fx_rate=:fx_rate,
                    fx_fee_cents=:fx_fee_cents,
                    transfer_fee_cents=:transfer_fee_cents,
                    import_charges_cents=:import_charges_cents
            """), self._order_params(order))

    def update_fulfillment(self, external_order_id: str, **fields) -> None:
        """Advance the order-flow columns WITHOUT touching the sale's
        economic truth (price/commission/`real_margin_cents` stay as
        saved).

        `realized_margin_cents` is the deliberate EXCEPTION: it is the
        corrected margin that only exists after the real acquisition
        cost (landed) is known — it never rewrites the frozen expected
        margin.

        The idempotency anchor: the dropship flow calls this the
        MOMENT a fact exists (state change, supplier_order_id,
        tracking) so a crash never loses it and a retry READS it
        instead of repeating the side effect.
        """
        allowed = (
            "sku_id", "destination_country", "destination_currency",
            "supplier_name", "supplier_order_id", "supplier_cost_cents",
            "freight_cents", "logistics_code",
            "landed_cost_cents", "realized_margin_cents",
            "issue_status", "frozen_status", "fund_status",
            "fulfillment_state", "payment_state",
            "tracking_number", "tracking_carrier", "tracking_status",
            "tracked_at",
            "fx_rate", "fx_fee_cents", "transfer_fee_cents",
            "import_charges_cents",
        )
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return
        assignments = ", ".join(f"{k} = :{k}" for k in updates)
        with self._begin() as conn:
            conn.execute(
                text(
                    "UPDATE orders SET " + assignments +
                    " WHERE external_order_id = :id" + self._tenant_filter
                ),
                {"id": external_order_id, **self._scope(), **updates},
            )

    def _order_params(self, order: StoredOrder) -> dict:
        return {
            "external_order_id": order.external_order_id,
            "tenant_id": self._tenant_id or "default",
            "channel": order.channel,
            "sku": order.sku,
            "quantity": order.quantity,
            "unit_price_cents": order.unit_price_cents,
            "commission_cents": order.commission_cents,
            "buyer_paid_shipping_cents": order.buyer_paid_shipping_cents,
            "verdict": order.verdict,
            "real_margin_cents": order.real_margin_cents,
            "fraud_flagged": 1 if order.fraud_flagged else 0,
            "sku_id": order.sku_id,
            "destination_country": order.destination_country,
            "destination_currency": order.destination_currency,
            "supplier_name": order.supplier_name,
            "supplier_order_id": order.supplier_order_id,
            "supplier_cost_cents": order.supplier_cost_cents,
            "freight_cents": order.freight_cents,
            "logistics_code": order.logistics_code,
            "landed_cost_cents": order.landed_cost_cents,
            "realized_margin_cents": order.realized_margin_cents,
            "issue_status": order.issue_status,
            "frozen_status": order.frozen_status,
            "fund_status": order.fund_status,
            "fulfillment_state": order.fulfillment_state,
            "payment_state": order.payment_state,
            "tracking_number": order.tracking_number,
            "tracking_carrier": order.tracking_carrier,
            "tracking_status": order.tracking_status,
            "tracked_at": order.tracked_at,
            "fx_rate": order.fx_rate,
            "fx_fee_cents": order.fx_fee_cents,
            "transfer_fee_cents": order.transfer_fee_cents,
            "import_charges_cents": order.import_charges_cents,
        }

    def find_by_external_id(self, external_id: str) -> StoredOrder | None:
        with self._connect() as conn:
            row = conn.execute(
                text("SELECT * FROM orders WHERE external_order_id = :id"
                     + self._tenant_filter),
                {"id": external_id, **self._scope()},
            ).mappings().first()
        return self._to_order(row) if row else None

    def find_by_supplier_order_id(self, supplier_order_id: str) -> StoredOrder | None:
        """Find OUR order by the SUPPLIER's (AliExpress) order id.

        The Message Push payload carries ``trade_order_id`` — the AE
        order OUR dropship flow placed and stored in
        ``supplier_order_id``. Newest wins: a re-placed order (old AE
        order cancelled) is the one the push is talking about.
        """
        if not supplier_order_id:
            return None
        with self._connect() as conn:
            row = conn.execute(
                text("SELECT * FROM orders WHERE supplier_order_id = :id"
                     + self._tenant_filter + " ORDER BY id DESC LIMIT 1"),
                {"id": supplier_order_id, **self._scope()},
            ).mappings().first()
        return self._to_order(row) if row else None

    def list_recent(self, limit: int = 50) -> list[StoredOrder]:
        with self._connect() as conn:
            rows = conn.execute(
                text("SELECT * FROM orders WHERE 1=1"
                     + self._tenant_filter + " ORDER BY id DESC LIMIT :limit"),
                {"limit": limit, **self._scope()},
            ).mappings().all()
        return [self._to_order(r) for r in rows]

    @staticmethod
    def _to_order(row) -> StoredOrder:
        def col(name: str, default: str = "") -> str:
            """Row access tolerant of a pre-evolution DB read: the
            migration adds the column, but defensive reads cost
            nothing and never break a half-evolved snapshot."""
            try:
                return row[name] or default
            except (KeyError, IndexError):
                return default

        def col_int(name: str) -> int:
            try:
                return int(row[name] or 0)
            except (KeyError, IndexError, TypeError, ValueError):
                return 0

        return StoredOrder(
            external_order_id=row["external_order_id"],
            channel=row["channel"],
            sku=row["sku"],
            quantity=row["quantity"],
            unit_price_cents=row["unit_price_cents"],
            commission_cents=row["commission_cents"],
            buyer_paid_shipping_cents=row["buyer_paid_shipping_cents"],
            verdict=row["verdict"] or "",
            real_margin_cents=row["real_margin_cents"] or 0,
            fraud_flagged=bool(row["fraud_flagged"]),
            created_at=row["created_at"] or "",
            sku_id=col("sku_id"),
            destination_country=col("destination_country"),
            destination_currency=col("destination_currency"),
            supplier_name=col("supplier_name"),
            supplier_order_id=col("supplier_order_id"),
            supplier_cost_cents=col_int("supplier_cost_cents"),
            freight_cents=col_int("freight_cents"),
            logistics_code=col("logistics_code"),
            landed_cost_cents=col_int("landed_cost_cents"),
            realized_margin_cents=col_int("realized_margin_cents"),
            issue_status=col("issue_status"),
            frozen_status=col("frozen_status"),
            fund_status=col("fund_status"),
            fulfillment_state=col("fulfillment_state"),
            payment_state=col("payment_state"),
            tracking_number=col("tracking_number"),
            tracking_carrier=col("tracking_carrier"),
            tracking_status=col("tracking_status"),
            tracked_at=col("tracked_at"),
            fx_rate=col("fx_rate"),
            fx_fee_cents=col_int("fx_fee_cents"),
            transfer_fee_cents=col_int("transfer_fee_cents"),
            import_charges_cents=col_int("import_charges_cents"),
        )


class SqlitePostingRepository(_BaseRepo):
    """Implements PostingRepository — the double-entry ledger."""

    def __init__(
        self,
        engine: Engine,
        tenant_id: str | None = None,
        connection: Connection | None = None,
    ) -> None:
        """The optional connection is how the Unit of Work adopts this repo."""
        self._engine = engine
        self._tenant_id = tenant_id
        self._connection = connection

    @property
    def _tenant_filter(self) -> str:
        return " AND tenant_id = :tenant_id" if self._tenant_id else ""

    def _scope(self) -> dict:
        return {"tenant_id": self._tenant_id} if self._tenant_id else {}

    def save(self, posting: StoredPosting) -> None:
        with self._begin() as conn:
            conn.execute(text("""
                INSERT INTO postings (description, lines_json, tenant_id)
                VALUES (:description, :lines_json, :tenant_id)
            """), {
                "description": posting.description,
                "lines_json": posting.lines_json,
                "tenant_id": self._tenant_id or "default",
            })

    def list_all(self) -> list[StoredPosting]:
        with self._connect() as conn:
            rows = conn.execute(
                text("SELECT * FROM postings WHERE 1=1"
                     + self._tenant_filter + " ORDER BY id"),
                self._scope(),
            ).mappings().all()
        return [
            StoredPosting(
                description=r["description"],
                lines_json=r["lines_json"],
                created_at=r["created_at"] or "",
            )
            for r in rows
        ]


# ---------------------------------------------------------------------------
# PDV session: the cash drawer's life (abertura → movements → fechamento)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PdvSession:
    """One cash session — from opening to closing."""

    id: int
    opened_at: str
    opening_cents: int
    operator: str = ""
    closed_at: str | None = None
    counted_cents: int | None = None
    """What the operator counted at closing (None = session open)."""

    @property
    def is_open(self) -> bool:
        return self.closed_at is None


@dataclass(frozen=True)
class PdvMovement:
    """One cash movement inside a session."""

    id: int
    session_id: int
    kind: str
    """sale_cash | sale_card | sale_pix | sangria | reforco"""

    sale_id: str = ""
    method: str = ""
    cents: int = 0
    note: str = ""
    created_at: str = ""


class SqlitePdvSessionRepository(_BaseRepo):
    """The cash drawer: sessions and movements, persisted.

    tenant_id: when set, sessions and movements are scoped to that
    tenant (API mode). None = unfiltered (local CLI mode).
    """

    def __init__(
        self,
        engine: Engine,
        tenant_id: str | None = None,
        connection: Connection | None = None,
    ) -> None:
        """The optional connection is how the Unit of Work adopts this repo."""
        self._engine = engine
        self._tenant_id = tenant_id
        self._connection = connection

    @property
    def _tenant_filter(self) -> str:
        return " AND tenant_id = :tenant_id" if self._tenant_id else ""

    def _scope(self) -> dict:
        return {"tenant_id": self._tenant_id} if self._tenant_id else {}

    def open_session(self, opening_cents: int, operator: str = "") -> PdvSession:
        """Open a new session — refuses if one is already open."""
        if self.current_session() is not None:
            raise ValueError(
                "a PDV session is already open — close it before opening another"
            )
        if opening_cents < 0:
            raise ValueError("opening fund cannot be negative")
        with self._begin() as conn:
            # RETURNING: works on SQLite (3.35+) AND PostgreSQL —
            # cursor.lastrowid is a SQLite/MySQL-only luxury.
            cursor = conn.execute(text("""
                INSERT INTO pdv_sessions (opening_cents, operator, tenant_id)
                VALUES (:opening, :operator, :tenant_id)
                RETURNING id
            """), {
                "opening": opening_cents,
                "operator": operator,
                "tenant_id": self._tenant_id or "default",
            })
            session_id = cursor.scalar_one()
        return PdvSession(
            id=session_id,
            opened_at=self._now(),
            opening_cents=opening_cents,
            operator=operator,
        )

    def current_session(self) -> PdvSession | None:
        """The open session, or None."""
        with self._connect() as conn:
            row = conn.execute(
                text("SELECT * FROM pdv_sessions"
                     " WHERE closed_at IS NULL" + self._tenant_filter
                     + " ORDER BY id DESC LIMIT 1"),
                self._scope(),
            ).mappings().first()
        return self._to_session(row) if row else None

    def add_movement(
        self,
        kind: str,
        cents: int,
        sale_id: str = "",
        method: str = "",
        note: str = "",
    ) -> PdvMovement:
        """Record a movement in the OPEN session (sale, sangria, reforço)."""
        session = self.current_session()
        if session is None:
            raise ValueError("no open PDV session — run abertura first")
        if cents < 0:
            raise ValueError("movement cannot be negative")
        if kind not in (
            "sale_cash", "sale_card", "sale_pix", "sangria", "reforco",
        ):
            raise ValueError(f"unknown movement kind: {kind}")
        with self._begin() as conn:
            cursor = conn.execute(text("""
                INSERT INTO pdv_movements
                    (session_id, kind, sale_id, method, cents, note, tenant_id)
                VALUES
                    (:session_id, :kind, :sale_id, :method, :cents, :note, :tenant_id)
                RETURNING id
            """), {
                "session_id": session.id,
                "kind": kind,
                "sale_id": sale_id,
                "method": method,
                "cents": cents,
                "note": note,
                "tenant_id": self._tenant_id or "default",
            })
            movement_id = cursor.scalar_one()
        return PdvMovement(
            id=movement_id,
            session_id=session.id,
            kind=kind,
            sale_id=sale_id,
            method=method,
            cents=cents,
            note=note,
            created_at=self._now(),
        )

    def close_session(self, counted_cents: int) -> dict:
        """Close the session and reconcile the drawer.

        Returns the reconciliation: expected cash in drawer vs what
        the operator counted. The difference is a FACT — recorded,
        never hidden.
        """
        session = self.current_session()
        if session is None:
            raise ValueError("no open PDV session to close")

        movements = self.list_movements(session.id)
        cash_sales = sum(m.cents for m in movements if m.kind == "sale_cash")
        sangrias = sum(m.cents for m in movements if m.kind == "sangria")
        reforcos = sum(m.cents for m in movements if m.kind == "reforco")
        card_sales = sum(m.cents for m in movements if m.kind == "sale_card")
        pix_sales = sum(m.cents for m in movements if m.kind == "sale_pix")

        expected = (
            session.opening_cents + cash_sales + reforcos - sangrias
        )
        difference = counted_cents - expected

        with self._begin() as conn:
            conn.execute(text("""
                UPDATE pdv_sessions
                SET closed_at = :closed_at, counted_cents = :counted
                WHERE id = :id AND closed_at IS NULL
            """), {
                "closed_at": self._now(),
                "counted": counted_cents,
                "id": session.id,
            })
        return {
            "session_id": session.id,
            "opening_cents": session.opening_cents,
            "cash_sales_cents": cash_sales,
            "card_sales_cents": card_sales,
            "pix_sales_cents": pix_sales,
            "sangria_cents": sangrias,
            "reforco_cents": reforcos,
            "expected_cents": expected,
            "counted_cents": counted_cents,
            "difference_cents": difference,
        }

    def list_movements(self, session_id: int) -> list[PdvMovement]:
        """Every movement of one session, oldest first."""
        with self._connect() as conn:
            rows = conn.execute(text("""
                SELECT * FROM pdv_movements
                WHERE session_id = :session_id ORDER BY id
            """), {"session_id": session_id}).mappings().all()
        return [
            PdvMovement(
                id=r["id"],
                session_id=r["session_id"],
                kind=r["kind"],
                sale_id=r["sale_id"] or "",
                method=r["method"] or "",
                cents=r["cents"],
                note=r["note"] or "",
                created_at=r["created_at"] or "",
            )
            for r in rows
        ]

    def list_recent_sales(self, limit: int = 20) -> list[PdvMovement]:
        """The last counter sales — for `historico`."""
        with self._connect() as conn:
            rows = conn.execute(text("""
                SELECT * FROM pdv_movements
                WHERE kind LIKE 'sale_%'
                ORDER BY id DESC LIMIT :limit
            """), {"limit": limit}).mappings().all()
        return [
            PdvMovement(
                id=r["id"],
                session_id=r["session_id"],
                kind=r["kind"],
                sale_id=r["sale_id"] or "",
                method=r["method"] or "",
                cents=r["cents"],
                note=r["note"] or "",
                created_at=r["created_at"] or "",
            )
            for r in rows
        ]

    def list_sessions(self) -> list[PdvSession]:
        """All sessions, newest first — the audit trail."""
        with self._connect() as conn:
            rows = conn.execute(text(
                "SELECT * FROM pdv_sessions ORDER BY id DESC"
            )).mappings().all()
        return [self._to_session(r) for r in rows]

    @staticmethod
    def _to_session(row) -> PdvSession:
        return PdvSession(
            id=row["id"],
            opened_at=row["opened_at"] or "",
            opening_cents=row["opening_cents"],
            operator=row["operator"] or "",
            closed_at=row["closed_at"],
            counted_cents=row["counted_cents"],
        )

    @staticmethod
    def _now() -> str:
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
