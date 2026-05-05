"""
Scheduled / manual CSV snapshots for KPIs. Canonical SQL notes and index expectations: `database/queries.md`.
"""
import os
from datetime import datetime

import database as db


def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


def _snapshot_queries():
    # Keep in sync with Reports tab SQL / v_* views — see database/queries.md.
    return {
        "branch_kpi": """
            SELECT br.name AS branch,
                   COUNT(o.order_id) AS orders,
                   SUM(CASE WHEN o.status='delivered' THEN 1 ELSE 0 END) AS completed,
                   ROUND(SUM(o.total_amount),0) AS revenue
            FROM Branch br
            LEFT JOIN `Order` o ON o.branch_id = br.branch_id
            GROUP BY br.branch_id, br.name
            ORDER BY revenue DESC
        """,
        "courier_kpi": """
            SELECT u.full_name AS courier,
                   COUNT(d.delivery_id) AS deliveries,
                   SUM(CASE WHEN d.status='delivered' THEN 1 ELSE 0 END) AS completed,
                   ROUND(AVG(TIMESTAMPDIFF(MINUTE,d.assigned_at,d.delivered_at)),1) AS avg_delivery_min
            FROM Courier cr
            JOIN User u ON cr.user_id = u.user_id
            LEFT JOIN Delivery d ON d.courier_id = cr.courier_id
            GROUP BY cr.courier_id, u.full_name
            ORDER BY completed DESC
        """,
    }


def save_daily_snapshots(snapshot_dir: str) -> list[str]:
    _ensure_dir(snapshot_dir)
    date_key = datetime.now().strftime("%Y%m%d")
    saved_files = []

    for name, sql in _snapshot_queries().items():
        df = db.query(sql)
        filepath = os.path.join(snapshot_dir, f"{name}_{date_key}.csv")
        df.to_csv(filepath, index=False)
        saved_files.append(filepath)
    return saved_files
