# Technical appendix (DBMS course)

One-page style reference: schema highlights, queries, indexes, migrations, design choices, and **rubric → artifact** mapping.

## Rubric → artifact

| Typical DBMS rubric item | Where to demonstrate |
|--------------------------|----------------------|
| Conceptual / relational design | `database/schema.sql` (entities: Order, Payment, Refund, Delivery, Inventory, Revenue, …) |
| ER / relationships | FK graph below; optional diagram export from MySQL Workbench |
| Non-trivial SQL (reports, KPIs) | `database/queries.md`, `pages/10_Reports.py`, `database.py` (`get_kpis`, `get_dashboard_trends`) |
| Transactions / ACID | `database.py` → `cancel_order_with_refund`: one `engine.begin()` scopes order cancel, refund row, payment update, revenue reversal |
| Views | `v_branch_daily_revenue`, `v_courier_performance` (migration `20260503_reporting_views`) |
| Physical design / indexes | Migration `20260502_query_performance_indexes`; commentary in `database/queries.md` |
| Evolution / migrations | `Schema_Migrations` table + `scripts/apply_migrations.py` |
| Error handling | `database.py` → `query_ex`; flagship pages: `pages/01_Dashboard.py`, `pages/02_orders.py`, `pages/10_Reports.py` |
| Security / least privilege | `.env.example` (read-only app user note); create `ghost_app_ro` with `SELECT` only for demos |
| Backup | `scripts/backup_database.py` or one-liner in **Backup** below |

## Schema highlights (ER sketch)

```mermaid
erDiagram
  Customer ||--o{ Order : places
  Branch ||--o{ Order : receives
  Order ||--o{ Order_Item : contains
  Order ||--o| Payment : paid_by
  Payment ||--o{ Refund : may_have
  Order ||--o{ Delivery : fulfilled_via
  Courier ||--o{ Delivery : assigned
  Branch ||--o{ Revenue : ledger
```

Core flow: **Customer → Order → Payment**; optional **Refund** tied to **Payment**; **Delivery** ties **Order** to **Courier**; **Revenue** ledger records **order_revenue** and expenses.

## Non-trivial queries (selection)

- **Dashboard KPIs / trends**: `get_kpis`, `get_dashboard_trends` in `database.py` (ledger vs delivered-order fallback).
- **Cancel + refund + reversal**: `cancel_order_with_refund` (single transaction, optimistic concurrency on `Order.status`).
- **Branch & courier analytics**: Reports page; courier path uses `v_courier_performance` when migrations applied.
- **Daily branch revenue shape**: `v_branch_daily_revenue` for time-series and drill-down.
- **Diagnostics**: audit / error logs (see app Diagnostics area and `database.py` helpers).

Full inventory: `database/queries.md`.

## Where indexes help

Secondary indexes added in **`20260502_query_performance_indexes`** target:

- Filter/join columns on **`Order`**, **`Delivery`**, **`Refund`**, **`Feedback`**, **`Audit_Log`**, **`System_Error_Log`** (see migration file for exact definitions).

Reporting views benefit from **`Order(branch_id, placed_at, status)`**-style access paths when the optimizer merges view definitions with predicates.

## Migration history (tracked)

| Version | Description |
|---------|-------------|
| `20260501_revenue_ledger` | `Revenue` table + backfill |
| `20260501_observability_tables` | Error + audit tables |
| `20260502_query_performance_indexes` | Reporting / operational indexes |
| `20260503_reporting_views` | `v_branch_daily_revenue`, `v_courier_performance` |

Apply: `python scripts/apply_migrations.py` (uses `Schema_Migrations`).

## Constraints & design decisions

### Foreign keys and ON DELETE

- **`Order` → Customer / Branch / Address**: mostly **`ON DELETE RESTRICT`** — prevents orphan orders and accidental loss of history when a master row is removed.
- **`Order_Item` → Order**: **`ON DELETE CASCADE`** — line items are wholly dependent on the order row (e.g. cleanup if an order row were removed in maintenance; normal cancel keeps the row and updates status).
- **`Payment` → Order**: **`RESTRICT`** — payments must be explicitly handled before order removal; aligns with refund and audit trails.
- **Refund → Payment**: **`RESTRICT`** — refunds stay tied to a stable payment record.
- **Delivery → Order**: **`RESTRICT`** — deliveries reference a business-meaningful order; cancel flows update status instead of deleting the order.

Rationale: **cancellations** are modeled as **state transitions + ledger reversals**, not as deleting `Order` rows, so inventory and revenue stay explainable.

### ENUM vs lookup tables

- **`Order.status`**, **`Payment.status`**, etc. use **ENUM/VARCHAR enums in schema** for speed of course delivery and simple CHECK-like constraints in MySQL.
- **`Revenue.txn_type`** is an **ENUM** in migration (`order_revenue`, `po_expense`, …): small closed set, no extra join.
- Tradeoff: adding a new status requires **DDL** (ALTER) vs a **lookup table** that only needs INSERT. For a bounded domain (order lifecycle), ENUM is acceptable; for extensible taxonomies, prefer lookup tables.

### Transaction boundary (cancel / refund / reversal)

`cancel_order_with_refund` runs **conditional UPDATE** on `Order`, optional **INSERT** into `Refund` and **UPDATE** on `Payment`, then **`_revenue_reversal_on_connection`** on the **same** SQLAlchemy connection inside **`with get_engine().begin()`**, so commit/rollback is **atomic** for that business operation.

## Read-only application user (optional)

For demos, create a MySQL user with **`SELECT`** on the application schema only; point `DB_USER` / `DB_PASS` at it. Writes (refunds, migrations) then require an elevated user or admin path — document that split for markers.

## Backup / export

**One-liner** (adjust user/host/db):

```bash
mysqldump -h 127.0.0.1 -P 3306 -u root -p ghost_kitchen > ghost_kitchen_backup.sql
```

**Script**: `python scripts/backup_database.py` writes a timestamped `.sql` under `backups/` using `DB_*` from `.env`.

## Integration tests

Set `RUN_DB_INTEGRATION_TESTS=1` to run `tests/integration/test_db_sandbox.py` (includes `query_ex` smoke and reporting view column checks when views exist).
