"""
Quick DBMS submission readiness checks.
Runs lightweight checks against DB connectivity and key reporting artifacts.
"""
from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import database as db


def _check(name: str, ok: bool, detail: str = "") -> tuple[bool, str]:
    mark = "PASS" if ok else "FAIL"
    suffix = f" - {detail}" if detail else ""
    return ok, f"[{mark}] {name}{suffix}"


def main() -> int:
    checks: list[tuple[bool, str]] = []

    ping = db.query_ex("SELECT 1 AS ok")
    checks.append(_check("DB connection", ping.ok, ping.error or ""))

    checks.append(_check("Revenue ledger table available", db.revenue_ledger_available()))

    views_ok = db.reporting_views_available()
    checks.append(_check("Reporting views available", views_ok))
    if views_ok:
        c = db.query_ex("SELECT * FROM v_courier_performance LIMIT 1")
        checks.append(_check("Courier view queryable", c.ok, c.error or ""))
        b = db.query_ex("SELECT * FROM v_branch_daily_revenue LIMIT 1")
        checks.append(_check("Branch daily view queryable", b.ok, b.error or ""))

    kpi = db.get_kpis()
    checks.append(_check("KPI read path", isinstance(kpi, dict) and "total_orders" in kpi))

    trends = db.get_dashboard_trends()
    checks.append(_check("Trends read path", isinstance(trends, dict)))

    all_ok = True
    for ok, line in checks:
        print(line)
        all_ok = all_ok and ok

    if not all_ok:
        print("\nOne or more checks failed. See FAIL lines above.")
        return 1

    print("\nAll readiness checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
