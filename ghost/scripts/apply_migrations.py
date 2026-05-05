import os
from dataclasses import dataclass
from typing import Callable
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine, text


@dataclass(frozen=True)
class Migration:
    version: str
    description: str
    run: Callable


def _db_url() -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    load_dotenv(os.path.join(base_dir, ".env"), override=True)
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", "3306"))
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASS", "")
    db_name = os.getenv("DB_NAME", "ghost_kitchen")
    u = quote_plus(str(user))
    p = quote_plus(str(password))
    return f"mysql+pymysql://{u}:{p}@{host}:{port}/{db_name}"


def _ensure_migrations_table(conn):
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS Schema_Migrations (
                version VARCHAR(50) PRIMARY KEY,
                description VARCHAR(255) NOT NULL,
                applied_at DATETIME NOT NULL DEFAULT NOW()
            )
            """
        )
    )


def _is_applied(conn, version: str) -> bool:
    res = conn.execute(
        text("SELECT COUNT(*) FROM Schema_Migrations WHERE version = :version"),
        {"version": version},
    ).scalar()
    return int(res or 0) > 0


def _record_applied(conn, migration: Migration):
    conn.execute(
        text(
            """
            INSERT INTO Schema_Migrations (version, description)
            VALUES (:version, :description)
            """
        ),
        {"version": migration.version, "description": migration.description},
    )


def _migration_20260501_revenue_ledger(conn):
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS Revenue (
                revenue_id INT AUTO_INCREMENT PRIMARY KEY,
                branch_id INT NOT NULL,
                txn_type ENUM('order_revenue','po_expense','other_expense','adjustment') NOT NULL,
                reference_id INT,
                reference_type VARCHAR(20),
                amount DECIMAL(12,2) NOT NULL,
                description TEXT,
                created_at DATETIME DEFAULT NOW(),
                CONSTRAINT fk_revenue_branch FOREIGN KEY (branch_id)
                    REFERENCES Branch(branch_id) ON UPDATE CASCADE ON DELETE RESTRICT,
                INDEX idx_revenue_branch (branch_id),
                INDEX idx_revenue_type (txn_type),
                INDEX idx_revenue_created (created_at)
            )
            """
        )
    )

    conn.execute(
        text(
            """
            INSERT INTO Revenue (branch_id, txn_type, reference_id, reference_type, amount, description, created_at)
            SELECT
                o.branch_id,
                'order_revenue',
                o.order_id,
                'Order',
                o.total_amount,
                CONCAT('Backfill: Order #', o.order_id, ' delivered'),
                COALESCE(o.updated_at, o.placed_at, NOW())
            FROM `Order` o
            WHERE o.status = 'delivered'
              AND NOT EXISTS (
                  SELECT 1
                  FROM Revenue r
                  WHERE r.txn_type = 'order_revenue'
                    AND r.reference_type = 'Order'
                    AND r.reference_id = o.order_id
              )
            """
        )
    )

    conn.execute(
        text(
            """
            INSERT INTO Revenue (branch_id, txn_type, reference_id, reference_type, amount, description, created_at)
            SELECT
                po.branch_id,
                'po_expense',
                po.po_id,
                'PO',
                po.total_cost,
                CONCAT('Backfill: PO #', po.po_id, ' placed'),
                COALESCE(po.ordered_at, NOW())
            FROM Purchase_Order po
            WHERE po.total_cost IS NOT NULL
              AND po.total_cost > 0
              AND NOT EXISTS (
                  SELECT 1
                  FROM Revenue r
                  WHERE r.txn_type = 'po_expense'
                    AND r.reference_type = 'PO'
                    AND r.reference_id = po.po_id
              )
            """
        )
    )


def _migration_20260501_observability_tables(conn):
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS System_Error_Log (
                error_id INT AUTO_INCREMENT PRIMARY KEY,
                source VARCHAR(120) NOT NULL,
                error_message TEXT NOT NULL,
                context_json JSON NULL,
                created_at DATETIME NOT NULL DEFAULT NOW(),
                INDEX idx_sys_error_source (source),
                INDEX idx_sys_error_created (created_at)
            )
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS Audit_Log (
                audit_id INT AUTO_INCREMENT PRIMARY KEY,
                actor_user_id INT NOT NULL,
                event_type VARCHAR(100) NOT NULL,
                entity_type VARCHAR(100) NOT NULL,
                entity_id INT NULL,
                details_json JSON NULL,
                created_at DATETIME NOT NULL DEFAULT NOW(),
                CONSTRAINT fk_audit_actor FOREIGN KEY (actor_user_id)
                    REFERENCES User(user_id) ON UPDATE CASCADE ON DELETE RESTRICT,
                INDEX idx_audit_event (event_type),
                INDEX idx_audit_entity (entity_type, entity_id),
                INDEX idx_audit_created (created_at)
            )
            """
        )
    )


def _migration_20260502_query_performance_indexes(conn):
    """Idempotent secondary indexes for common filters (skip if name already exists)."""
    statements = [
        "CREATE INDEX idx_order_branch_status_placed ON `Order` (branch_id, status, placed_at)",
        "CREATE INDEX idx_delivery_courier_status ON Delivery (courier_id, status)",
        "CREATE INDEX idx_delivery_order_id ON Delivery (order_id)",
        "CREATE INDEX idx_refund_status_created ON Refund (status, created_at)",
        "CREATE INDEX idx_feedback_order_id ON Feedback (order_id)",
        "CREATE INDEX idx_feedback_customer_id ON Feedback (customer_id)",
        "CREATE INDEX idx_staff_schedule_branch_date ON Staff_Schedule (branch_id, date)",
        "CREATE INDEX idx_payment_order_id ON Payment (order_id)",
        "CREATE INDEX idx_order_customer_placed ON `Order` (customer_id, placed_at)",
        "CREATE INDEX idx_audit_actor_created ON Audit_Log (actor_user_id, created_at)",
    ]
    for ddl in statements:
        try:
            conn.execute(text(ddl))
        except Exception as e:
            msg = str(e)
            if "1061" in msg or "Duplicate key name" in msg:
                continue
            raise
    try:
        conn.execute(
            text(
                "CREATE INDEX idx_revenue_branch_created ON Revenue (branch_id, created_at)"
            )
        )
    except Exception as e:
        msg = str(e)
        if "1061" in msg or "Duplicate key name" in msg:
            return
        if "1146" in msg or "doesn't exist" in msg.lower():
            return
        raise


def _migration_20260503_reporting_views(conn):
    """Analytical views for Reports (see database/queries.md)."""
    conn.execute(text("DROP VIEW IF EXISTS v_courier_performance"))
    conn.execute(
        text(
            """
            CREATE VIEW v_courier_performance AS
            SELECT
                cr.courier_id,
                u.full_name AS courier,
                COUNT(d.delivery_id) AS deliveries,
                SUM(CASE WHEN d.status = 'delivered' THEN 1 ELSE 0 END) AS completed,
                SUM(CASE WHEN d.status = 'failed' THEN 1 ELSE 0 END) AS failed,
                ROUND(AVG(TIMESTAMPDIFF(MINUTE, d.assigned_at, d.delivered_at)), 1) AS avg_delivery_min,
                COALESCE(ROUND(AVG(f.delivery_rating), 2), cr.rating) AS delivery_rating_avg,
                cr.rating AS profile_rating
            FROM Courier cr
            JOIN User u ON cr.user_id = u.user_id
            LEFT JOIN Delivery d ON d.courier_id = cr.courier_id
            LEFT JOIN Feedback f ON f.order_id = d.order_id
            GROUP BY cr.courier_id, u.full_name, cr.rating
            """
        )
    )
    conn.execute(text("DROP VIEW IF EXISTS v_branch_daily_revenue"))
    conn.execute(
        text(
            """
            CREATE VIEW v_branch_daily_revenue AS
            SELECT
                br.branch_id,
                br.name AS branch_name,
                DATE(o.placed_at) AS revenue_day,
                SUM(CASE WHEN o.status = 'delivered' THEN 1 ELSE 0 END) AS completed_orders,
                COUNT(*) AS orders_placed,
                ROUND(COALESCE(SUM(CASE WHEN o.status = 'delivered' THEN o.total_amount ELSE 0 END), 0), 2)
                    AS delivered_revenue_pkr
            FROM `Order` o
            JOIN Branch br ON br.branch_id = o.branch_id
            GROUP BY br.branch_id, br.name, DATE(o.placed_at)
            """
        )
    )


MIGRATIONS = [
    Migration(
        version="20260501_revenue_ledger",
        description="Create Revenue ledger and backfill historic orders/POs.",
        run=_migration_20260501_revenue_ledger,
    ),
    Migration(
        version="20260501_observability_tables",
        description="Create system error and audit log tables.",
        run=_migration_20260501_observability_tables,
    ),
    Migration(
        version="20260502_query_performance_indexes",
        description="Add secondary indexes for orders, deliveries, refunds, feedback, audit.",
        run=_migration_20260502_query_performance_indexes,
    ),
    Migration(
        version="20260503_reporting_views",
        description="Create v_courier_performance and v_branch_daily_revenue reporting views.",
        run=_migration_20260503_reporting_views,
    ),
]


def main():
    engine = create_engine(_db_url(), pool_pre_ping=True)
    applied_count = 0
    skipped_count = 0

    with engine.begin() as conn:
        _ensure_migrations_table(conn)
        for migration in MIGRATIONS:
            if _is_applied(conn, migration.version):
                skipped_count += 1
                print(f"[SKIP] {migration.version} already applied")
                continue
            migration.run(conn)
            _record_applied(conn, migration)
            applied_count += 1
            print(f"[OK] Applied {migration.version} - {migration.description}")

    print(f"Done. applied={applied_count} skipped={skipped_count}")


if __name__ == "__main__":
    main()
