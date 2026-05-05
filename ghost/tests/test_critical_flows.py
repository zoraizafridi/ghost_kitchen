import unittest
from unittest.mock import patch

import pandas as pd

import database
import courier_assignment
from services import order_service


class TestCriticalFlows(unittest.TestCase):
    def test_payment_status_for_cash_delivered(self):
        status, paid_at = database.payment_status_for_order("cash", "delivered")
        self.assertEqual(status, "completed")
        self.assertIsNotNone(paid_at)

    def test_payment_status_for_online_pending(self):
        status, paid_at = database.payment_status_for_order("online", "pending")
        self.assertEqual(status, "pending")
        self.assertIsNone(paid_at)

    @patch("database.revenue_ledger_available", return_value=True)
    @patch("database.scalar", return_value=0)
    @patch("database.query")
    @patch("database.execute")
    def test_ensure_order_revenue_entry_inserts_when_missing(self, mock_execute, mock_query, *_):
        mock_query.return_value = pd.DataFrame([{"branch_id": 2, "total_amount": 1500}])
        database._ensure_order_revenue_entry(10)
        self.assertTrue(mock_execute.called)

    @patch("database.get_feedback_by_order")
    @patch("database._refresh_courier_rating_for_order")
    @patch("database.execute", return_value=True)
    def test_submit_feedback_inserts_new(self, mock_execute, mock_refresh, mock_get):
        mock_get.return_value = pd.DataFrame()
        ok = database.submit_feedback(1, 1, 5, 4, "good")
        self.assertTrue(ok)
        self.assertTrue(mock_execute.called)
        mock_refresh.assert_called_once_with(1)

    @patch("database.get_feedback_by_order")
    @patch("database._refresh_courier_rating_for_order")
    @patch("database.execute", return_value=True)
    def test_submit_feedback_updates_existing(self, mock_execute, mock_refresh, mock_get):
        mock_get.return_value = pd.DataFrame([{"feedback_id": 5}])
        ok = database.submit_feedback(1, 1, 4, 4, "updated")
        self.assertTrue(ok)
        self.assertTrue(mock_execute.called)
        mock_refresh.assert_called_once_with(1)

    @patch("database._refresh_courier_rating")
    @patch("database.scalar", return_value=7)
    def test_refresh_courier_rating_for_order_uses_assigned_delivery(self, mock_scalar, mock_refresh):
        ok = database._refresh_courier_rating_for_order(22)
        self.assertTrue(ok)
        mock_scalar.assert_called_once()
        mock_refresh.assert_called_once_with(7)

    @patch("courier_assignment.get_order_city_pair", return_value=("Karachi", "Lahore"))
    @patch("courier_assignment.assign_pending_orders_fifo")
    def test_assign_courier_blocks_city_mismatch(self, mock_fifo, *_):
        ok = courier_assignment.assign_courier_to_order(99)
        self.assertFalse(ok)
        mock_fifo.assert_not_called()

    @patch("services.order_service.db.log_system_error")
    @patch("services.order_service.db.get_engine")
    def test_create_order_atomic_returns_error_on_exception(self, mock_get_engine, mock_log_error):
        class _BrokenBegin:
            def __enter__(self):
                raise RuntimeError("db down")

            def __exit__(self, exc_type, exc, tb):
                return False

        class _BrokenEngine:
            def begin(self):
                return _BrokenBegin()

        mock_get_engine.return_value = _BrokenEngine()

        result = order_service.create_order_atomic(
            cust_name="A",
            cust_phone="+923001112233",
            branch_id=1,
            street="x",
            area="y",
            city="Karachi",
            zone_id=1,
            promo_id_val=None,
            subtotal=100.0,
            total_discount=0.0,
            delivery_fee=10.0,
            total=110.0,
            notes="n",
            cart={1: {"qty": 1, "price": 100.0}},
            payment_method="cash",
            payment_details={"method": "cash"},
        )

        self.assertFalse(result.success)
        self.assertIsNotNone(result.error)
        self.assertTrue(mock_log_error.called)

    @patch("database.log_audit_event")
    @patch("database.revenue_ledger_available", return_value=False)
    @patch("database.execute", return_value=True)
    @patch("database.query_ex")
    def test_cancel_order_with_refund_marks_pending_cash_payment_failed(self, mock_query_ex, mock_execute, *_):
        mock_query_ex.return_value = database.QueryOutcome(
            True,
            pd.DataFrame(
                [
                    {
                        "order_id": 23,
                        "status": "pending",
                        "total_amount": 545.0,
                        "payment_id": 9,
                        "pay_status": "pending",
                        "method": "cash",
                    }
                ]
            ),
            None,
        )

        ok, msg, refund_amt = database.cancel_order_with_refund(23, 18, "Customer requested cancellation")

        self.assertTrue(ok)
        self.assertEqual(msg, "Cancelled.")
        self.assertEqual(refund_amt, 0.0)
        sql_calls = " ".join(call.args[0] for call in mock_execute.call_args_list)
        self.assertIn("UPDATE `Order` SET status='cancelled'", sql_calls)
        self.assertIn("UPDATE Delivery", sql_calls)
        self.assertIn("UPDATE Payment SET status='failed'", sql_calls)

    @patch("database.log_audit_event")
    @patch("database._ensure_order_reversal_entry")
    @patch("database.revenue_ledger_available", return_value=True)
    @patch("database.execute", return_value=True)
    @patch("database.scalar", return_value=None)
    @patch("database.query_ex")
    def test_cancel_order_with_refund_creates_refund_for_completed_payment(self, mock_query_ex, mock_scalar, mock_execute, *_):
        mock_query_ex.return_value = database.QueryOutcome(
            True,
            pd.DataFrame(
                [
                    {
                        "order_id": 24,
                        "status": "confirmed",
                        "total_amount": 700.0,
                        "payment_id": 11,
                        "pay_status": "completed",
                        "method": "card",
                    }
                ]
            ),
            None,
        )

        ok, msg, refund_amt = database.cancel_order_with_refund(24, 18, "Customer requested cancellation")

        self.assertTrue(ok)
        self.assertEqual(msg, "Cancelled.")
        self.assertEqual(refund_amt, 700.0)
        sql_calls = " ".join(call.args[0] for call in mock_execute.call_args_list)
        self.assertIn("INSERT INTO Refund", sql_calls)


if __name__ == "__main__":
    unittest.main()
