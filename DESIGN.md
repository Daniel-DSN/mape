# Mape — Núcleo: Design Document

> The core (núcleo) is the pure heart of the product: **formula + laws + verdict**.
> It never performs I/O, never stores data, never talks to APIs.
> Everything else in the system exists to FEED the core or to OBEY it.

---

## 1. Working pact

Every piece is built in this order, one at a time:

1. **Directive** — the owner describes the want, in plain language.
2. **Flowchart** — the piece is drawn before any code.
3. **Correction** — the owner edits until the design matches the business.
4. **Build** — build exactly what was approved. Nothing more.
5. **Prove** — tests + simulation. Then the next piece.

---

## 2. The product cycle (the flowchart of a product's life)

Researched against the real APIs (Mercado Livre + Mercado Pago docs, 2026):

```
[SOURCING]  supplier catalog consulted → unit cost known
     │
     ▼
[PRICING]   the formula runs with REAL quotes:
            · commission → GET /sites/MLB/listing_prices
              (price, category, listing_type, logistic_type, shipping_mode)
            · shipping   → GET /users/$ID/shipping_options/free
              (dimensions HxWxL,weight · item_price · free_shipping true/false)
            · if price ≥ TH (free-shipping threshold): seller absorbs shipping
     │         minimum viable price solved → price approved
     ▼
[LISTING]   published on the channel at a price that clears all floors
     │
     ▼
[SALE]      order arrives (webhook orders_v2). The order CARRIES the truth:
            · order_items[].sale_fee       → the commission actually charged
            · payments[].shipping_cost      → what the buyer paid for shipping
            · gross_price, discounts.seller → campaign cost borne by the seller
            · tags: paid, fraud_risk_detected, not_delivered…
     │
     ▼  CHECKPOINT: the core re-computes the formula with the REAL values
     │  verdict: PROCEED / RECHECK / QUARANTINE / DISCARD
     ▼
[VERIFIED]  the sale is confirmed (human looks, laws pass)
     │
     ├── local stock → stock moves out
     └── no stock     → supplier order (dropshipping) → supplier ships direct
     │
     ▼
[DISPATCHED] shipment status: shipped (status_history.date_shipped)
     │
     ▼
[DELIVERED]  shipment status: delivered (status_history.date_delivered)
     │
     ▼
[SETTLED]    the channel releases the money (~14–21 days after delivery);
             supplier paid (if dropship); margin recorded in the books
     │
     ▼  (post-sale branch: RETURNED — CDC 7-day remorse; return shipment
        has its own base_cost — the return provision is not an abstraction)
```

**Every arrow is a checkpoint.** No step advances without the core recomputing
the formula from scratch with fresh variable values.

---

## 3. The formula

All monetary values are **integer cents** (never floats). Rates are `Decimal`.

```
gross_revenue     = unit_price × quantity
cost_of_goods     = unit_cost × quantity
channel_costs     = commission + flat_fee + net_shipping
net_shipping      = shipping_cost − shipping_paid   (the subsidy YOU pay)
seller_discount   = the seller-funded share of campaign discounts

operating_margin  = gross_revenue − cost_of_goods − channel_costs
                   − seller_discount − payment_fee

real_margin       = operating_margin − tax − return_provision   ← THE number
real_margin_pct   = real_margin / gross_revenue
```

### Variable map (every variable, what it explains, where it comes from)

| Field | Explains | Source (researched) |
|---|---|---|
| `unit_price_cents` | what the customer pays per unit | order (real) / listing (registered) |
| `registered_price_cents` | the price WE published | our catalog |
| `quantity` | units in this sale | order |
| `unit_cost_cents` | what the supplier charges you | supplier catalog |
| `commission_cents` | the marketplace's total cut | `order_items[].sale_fee` (REAL); estimate: `listing_prices.sale_fee_amount` |
| `flat_fee_cents` | fixed fee per sale — varies by LOGISTICS TYPE | `listing_prices.sale_fee_details.fixed_fee` |
| `shipping_cost_cents` | what delivery really costs | `shipment.base_cost` / `shipping_options/free → list_cost` |
| `shipping_paid_cents` | what the buyer paid for shipping | `payments[].shipping_cost` / `shipping_option.cost` |
| `seller_discount_cents` | YOUR share of a campaign discount | `GET /orders/$ID/discounts → details[].items[].amounts.seller` |
| `payment_fee_cents` | money handler's fee (counter sales) | Mercado Pago rates (counter channel only) |
| `tax_cents` | the state's share | Simples Nacional (reserved; 0 until CNPJ) |
| `return_provision_cents` | statistical cost of 7-day remorse returns | product history (reserved; 0 at first) |
| `mandatory_free_shipping` | price ≥ threshold → free shipping is OBLIGATORY | `items/$ID → shipping.tags["mandatory_free_shipping"]` |

### Canonical example — why the formula exists

The same mug (cost R$ 12.00) at three checkpoints:

| | Counter | ML below TH | ML above TH (free shipping) |
|---|---|---|---|
| price | 25.00 | 25.00 | 45.00 |
| commission (14%) | 0 | −3.50 | −6.30 |
| shipping you absorb | 0 | 0 (buyer pays) | −19.90 |
| **real margin** | **13.00 (52%)** | **9.50 (38%)** | **6.80 (15.1%)** |

At 25.00 WITH mandatory free shipping the sale is a **loss** (−1.20).
The formula does not opine — it reveals.

### The inverse: `minimum_viable_price`

Given costs, rates and floors, solve for the price:

```
price·q·k − D ≥ floor,   k = 1 − commission − payment − tax − provision rates
                          D = cost·q + flat_fee + net_shipping + seller_discount
```

Two floors (absolute cents + percent) → two candidate prices → the maximum wins,
rounded UP to whole cents. Round-trip verified against `compute_margin`.

---

## 4. Core components (nine modules, all pure)

**The nucleus** — formula + laws + verdict. Nothing here does I/O.

| Module | Responsibility | Pattern |
|---|---|---|
| `money.py` | float-from-API → integer cents (half-up), display | — |
| `formula.py` | snapshot → truth (`compute_margin`); inverse (`minimum_viable_price`) | pure function |
| `laws.py` | the invariants over the formula's output | chain of responsibility |
| `checkpoint.py` | run formula + laws → verdict with full evidence | strategy + facade |
| `pipeline.py` | the lifecycle state machine (the cycle above) | state pattern |
| `contracts.py` | ports (protocols) + normalized event DTOs | ports & adapters |

**Pure domain services** — also no I/O, fed by the runtime.

| Module | Responsibility |
|---|---|
| `accounting.py` | double-entry bookkeeping; a `Posting` that doesn't balance refuses to exist |
| `seasonal.py` | month → multiplier for trend scores (Brazilian retail calendar) |
| `stock.py` | ruptures, minimums, reorder points, alerts — decisions, no storage |

The Ports declared in `contracts.py` are implemented **outside** the core:
`gateway/` and `translator/` (marketplace quotes), `supplier/` (catalog),
`persistence/` (repositories), `trends/` (keyword sources).


### The laws (each research-justified)

| Law | Fires when | Verdict |
|---|---|---|
| `price_positive` | unit price ≤ 0 | QUARANTINE |
| `margin_floor` | real margin below floor (cents OR percent — most restrictive wins) | QUARANTINE |
| `fraud_free` | ML tagged `fraud_risk_detected` — doc: "the order must be cancelled" | QUARANTINE |
| `cost_known` | unit cost = 0 (cannot judge) | RECHECK |
| `cost_trusted` | cost changed since last checkpoint | RECHECK |
| `price_matches` | charged price ≠ registered price | RECHECK |
| `stock_available` | local fulfillment without stock | RECHECK |
| `shipping_cost_known` | `mandatory_free_shipping` but `shipping_cost_cents = 0` — the connector failed to feed the real cost | RECHECK |
| `no_duplicates` | the same external order arrives twice | DISCARD |

### Verdicts

- `PROCEED` — all laws pass; the step advances.
- `RECHECK` — something changed or is missing: stop the world, re-verify with fresh data.
- `QUARANTINE` — economic violation or fraud: the product is isolated until a human releases it.
- `DISCARD` — the event is rejected with no side effects (duplicate, out-of-pipeline).

### Margin floors (agreed defaults, config-adjustable)

- Marketplace: 15% of revenue
- Counter (PDV): 10% of revenue
- Absolute floor: R$ 2.00 per sale (protects cheap items)
- The most restrictive of the two wins. Events may override per-case (conscious promo).

### Stages

`sourced → priced → listed → sold → verified → dispatched → delivered → settled`
plus side states: `quarantined`, `returned`, `cancelled`.

---

## 5. What the core is NOT

- No storage (the ledger lives outside).
- No I/O (connectors feed variables; the core never asks).
- No side effects (the verdict says GO; executors outside act).

---

## 6. Sources (facts that shaped this design)

- ML "Custos por vender": commission via `GET /sites/MLB/listing_prices`;
  fixed fee now depends on `logistic_type` + `shipping_mode`; MLB percentage
  varies by category, price range and commercial factors — **always query, never hardcode**.
- ML "Custos de envio": seller cost via
  `GET /users/$ID/shipping_options/free` (dimensions, price, free_shipping);
  buyer cost via `GET /items/$ID/shipping_options?zip_code=…`;
  `mandatory_free_shipping` tag above the threshold.
- ML Orders: `order_items[].sale_fee` (real commission),
  `payments[].shipping_cost` (buyer-paid shipping), `gross_price` formula,
  `GET /orders/$ID/discounts` (seller-funded share), tag
  `fraud_risk_detected`, `total_amount_with_shipping = total_amount +
  taxes.amount + lead_time.cost`.
- ML Shipments: `base_cost`, `order_cost` (seller's shipping cost),
  `status_history.date_shipped/date_delivered`, return shipments carry their own cost.
- Mercado Pago: is the embedded processor on ML (fee already inside the
  commission); on the counter it charges per payment method (rates are
  configuration, not architecture).
