# Query inventory (viva / performance notes)

Purpose: map **non-trivial SQL** to **business intent** and **expected index use**.  
Applied secondary indexes: migration `20260502_query_performance_indexes` in `scripts/apply_migrations.py`.

## Headline KPIs & trends

| Location | Query role | Index help |
|----------|------------|------------|
| `database.py` → `get_kpis` | Dashboard tiles (revenue, orders, feedback, refunds, branches) | `Order(status)`, `Feedback` aggregates; with ledger: `Revenue(branch_id, created_at)` |
| `database.py` → `get_dashboard_trends` | 7-day vs prior-7-day revenue, orders, rating | Same as above; date predicates on `placed_at` / `created_at` / `submitted_at` |

## Operational & financial

| Location | Query role | Index help |
|----------|------------|------------|
| `database.py` → `cancel_order_with_refund` | Single transaction: optimistic `Order` update, optional `Refund`/`Payment`, `OrderReversal` / revenue reversal | `Order(order_id)`, `Payment(order_id)` |
| `database.py` → revenue / ledger helpers | Net revenue, reversals | `Revenue(branch_id, created_at)`, `reference_id` patterns |
| `pages/05_Payments.py` (and related) | Refund queues, payment status | `Refund(status)`, `Payment(order_id)` |

## Reporting & analytics

| Location | Query role | Index help |
|----------|------------|------------|
| View `v_branch_daily_revenue` | Branch × day: delivered revenue vs placed orders | `Order(branch_id, placed_at, status)` |
| View `v_courier_performance` | Courier throughput, SLA-ish minutes, ratings | `Delivery(courier_id)`, join to `Feedback(order_id)` |
| `pages/10_Reports.py` | Branch KPI table; courier tab prefers view when present | Branch/order joins; view simplifies repeated GROUP BY |
| `services/report_service.py` | CSV snapshots (`branch_kpi`, `courier_kpi`) | Same as Reports |

## Diagnostics

| Location | Query role | Index help |
|----------|------------|------------|
| Diagnostics pages / `database.py` | Audit trail, system errors, slow-query hints | Migration indexes on `Audit_Log`, `System_Error_Log` timestamps |

## How to check a view exists

`database.py` → `reporting_views_available()` queries `information_schema.views` for `v_branch_daily_revenue` and `v_courier_performance`.
