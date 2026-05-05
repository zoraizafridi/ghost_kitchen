import os
import time
import unittest

import database as db


@unittest.skipUnless(
    os.getenv("RUN_DB_INTEGRATION_TESTS", "0") == "1",
    "Set RUN_DB_INTEGRATION_TESTS=1 to run DB integration tests.",
)
class TestDbSandboxIntegration(unittest.TestCase):
    def test_build_where_clause_helper(self):
        self.assertEqual(db.build_where_clause([]), "1=1")
        self.assertEqual(db.build_where_clause(["1=1", "o.status = :status"]), "1=1 AND o.status = :status")

    def test_query_ex_accepts_date_and_status_params(self):
        out = db.query_ex(
            """
            SELECT COUNT(*) AS cnt
            FROM `Order`
            WHERE status = :status
              AND DATE(placed_at) <= :to_date
            """,
            {"status": "pending", "to_date": time.strftime("%Y-%m-%d")},
        )
        self.assertTrue(out.ok, msg=out.error)
        self.assertIn("cnt", {c.lower() for c in out.dataframe.columns})

    def test_revenue_table_available(self):
        self.assertTrue(db.revenue_ledger_available())

    def test_error_log_insert_and_cleanup(self):
        msg = "integration-test-error-entry"
        db.log_system_error(
            source="tests.integration.test_db_sandbox",
            error_message=msg,
            context_json={"suite": "integration"},
        )
        row = db.query(
            """
            SELECT error_id
            FROM System_Error_Log
            WHERE source = :source
              AND error_message = :message
            ORDER BY error_id DESC
            LIMIT 1
            """,
            {"source": "tests.integration.test_db_sandbox", "message": msg},
        )
        self.assertFalse(row.empty)
        error_id = int(row.iloc[0]["error_id"])
        db.execute("DELETE FROM System_Error_Log WHERE error_id = :id", {"id": error_id})

    def test_manual_automation_calls_do_not_raise(self):
        db.run_manual_reconcile()
        db.run_manual_fifo_assignment()
        db.run_manual_auto_receive()

    def test_query_ex_reports_success_on_select_one(self):
        out = db.query_ex("SELECT 1 AS n")
        self.assertTrue(out.ok)
        self.assertFalse(out.empty)
        self.assertIsNone(out.error)

    def test_v_courier_performance_columns_when_view_exists(self):
        if not db.reporting_views_available():
            self.skipTest("Apply migration 20260503_reporting_views (python scripts/apply_migrations.py).")
        out = db.query_ex("SELECT * FROM v_courier_performance LIMIT 1")
        self.assertTrue(out.ok, msg=out.error)
        cols = {c.lower() for c in out.dataframe.columns}
        expected = {
            "courier",
            "deliveries",
            "completed",
            "failed",
            "avg_delivery_min",
            "delivery_rating_avg",
            "profile_rating",
        }
        self.assertTrue(expected.issubset(cols), msg=f"got columns {cols}")

    def test_v_branch_daily_revenue_columns_when_view_exists(self):
        if not db.reporting_views_available():
            self.skipTest("Apply migration 20260503_reporting_views (python scripts/apply_migrations.py).")
        out = db.query_ex("SELECT * FROM v_branch_daily_revenue LIMIT 1")
        self.assertTrue(out.ok, msg=out.error)
        cols = {c.lower() for c in out.dataframe.columns}
        expected = {
            "branch_id",
            "branch_name",
            "revenue_day",
            "completed_orders",
            "orders_placed",
            "delivered_revenue_pkr",
        }
        self.assertTrue(expected.issubset(cols), msg=f"got columns {cols}")

    def test_record_purchase_order_expense_inserts_ledger_row(self):
        if not db.revenue_ledger_available():
            self.skipTest("Revenue ledger not available.")
        branch = db.query("SELECT branch_id FROM Branch ORDER BY branch_id LIMIT 1")
        if branch.empty:
            self.skipTest("No branch available.")
        branch_id = int(branch.iloc[0]["branch_id"])
        po_id = int(time.time())
        ok = db.record_purchase_order_expense(po_id=po_id, branch_id=branch_id, total_cost=123.45)
        self.assertTrue(ok)
        row = db.query(
            """
            SELECT revenue_id
            FROM Revenue
            WHERE txn_type = 'po_expense'
              AND reference_type = 'PO'
              AND reference_id = :pid
            ORDER BY revenue_id DESC
            LIMIT 1
            """,
            {"pid": po_id},
        )
        self.assertFalse(row.empty)
        rid = int(row.iloc[0]["revenue_id"])
        db.execute("DELETE FROM Revenue WHERE revenue_id = :rid", {"rid": rid})

    def test_staff_hire_like_insert_and_cleanup(self):
        role_row = db.query("SELECT role_id FROM Role WHERE name = 'cashier' LIMIT 1")
        branch_row = db.query("SELECT branch_id FROM Branch ORDER BY branch_id LIMIT 1")
        if role_row.empty or branch_row.empty:
            self.skipTest("Missing role/branch seed rows.")
        role_id = int(role_row.iloc[0]["role_id"])
        branch_id = int(branch_row.iloc[0]["branch_id"])
        stamp = int(time.time())
        email = f"itest_{stamp}@example.com"
        phone = f"0300{stamp % 10000000:07d}"
        uid = db.execute_get_id(
            """
            INSERT INTO User (full_name, email, phone, password_hash, branch_id, is_active)
            VALUES (:name, :email, :phone, :hash, :bid, 1)
            """,
            {
                "name": "Integration Hire",
                "email": email,
                "phone": phone,
                "hash": "not_used_in_test",
                "bid": branch_id,
            },
        )
        self.assertTrue(uid)
        ok = db.execute(
            "INSERT INTO User_Role_Map (user_id, role_id) VALUES (:uid, :rid)",
            {"uid": int(uid), "rid": role_id},
        )
        self.assertTrue(ok)
        row = db.query(
            "SELECT user_id FROM User WHERE user_id = :uid AND branch_id = :bid",
            {"uid": int(uid), "bid": branch_id},
        )
        self.assertFalse(row.empty)
        db.execute("DELETE FROM User WHERE user_id = :uid", {"uid": int(uid)})


if __name__ == "__main__":
    unittest.main()
