import streamlit as st

st.set_page_config(page_title="Dashboard", layout="wide")

import pandas as pd
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from config import REFRESH
import charts
from auth_manager import require_auth
from styles import inject_css, status_badge, section_header, alert_card, pending_action_card
from charts import hbar, pie, line, bar
from streamlit_autorefresh import st_autorefresh
from ui_helpers import db_error


name, role, branch_id, _auth_uid = require_auth()
inject_css()

_db_live = db.query_ex("SELECT 1 AS _ok")
if not _db_live.ok:
    db_error(
        "Could not reach the database. Confirm MySQL is running and `DB_*` in `.env` matches your server.",
        _db_live.error or "",
        stop=True,
    )

db.auto_receive_purchase_orders()

is_admin = role == "admin"
scope_params = {} if is_admin else {"branch_id": int(branch_id or 0)}

kpis = db.get_kpis(branch_id=branch_id, role=role)
trends = db.get_dashboard_trends(branch_id=branch_id, role=role) or {}
total_revenue   = kpis["total_revenue"]
total_orders    = kpis["total_orders"]
active_orders   = kpis["active_orders"]
avg_rating      = kpis["avg_rating"]
total_customers = kpis["total_customers"]
low_stock_count = kpis["low_stock_count"]
pending_refunds = kpis["pending_refunds"]
active_branches = kpis["active_branches"]
feedback_rows = int(kpis.get("feedback_rows") or 0)
cust_fb = int(kpis.get("customers_with_feedback") or 0)

def _pct_delta(v):
    if v is None:
        return None
    return f"{v:+.1f}%"

def _rating_delta(v):
    if v is None:
        return None
    return f"{v:+.2f}"


st_autorefresh(interval=REFRESH["DASHBOARD_MS"], key="dashboard_autorefresh")
st.markdown("---")
st.caption(f"Live dashboard. Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
st.markdown("---")


r1c1, r1c2, r1c3, r1c4 = st.columns(4)
r1c1.metric(
    "Total Revenue",
    f"PKR {float(total_revenue or 0):,.0f}",
    delta=_pct_delta(trends.get("revenue_delta_pct")),
    help="Delta compares net revenue in the last 7 days to the previous 7 days (ledger or delivered orders).",
)
r1c2.metric(
    "Total Orders",
    f"{int(total_orders or 0):,}",
    help="All-time orders placed. See Reports for branch and courier throughput.",
)
r1c3.metric("Active Orders", f"{int(active_orders or 0)}")
r1c4.metric(
    "Avg Rating",
    f"{avg_rating} / 5" if avg_rating is not None else "— / 5",
    delta=_rating_delta(trends.get("rating_delta")),
    help="Lifetime average from Feedback. Delta compares last 7 days vs prior 7 days.",
)

r2c1, r2c2, r2c3, r2c4 = st.columns(4)
r2c1.metric(
    "Customers",
    f"{int(total_customers or 0):,}",
    delta=f"{cust_fb} w/ feedback" if cust_fb else None,
    help=f"{feedback_rows} feedback row(s); {cust_fb} distinct customers have submitted feedback.",
)
r2c2.metric("Low Stock Alerts", f"{int(low_stock_count or 0)}")
r2c3.metric("Pending Refunds", f"{int(pending_refunds or 0)}")
r2c4.metric("Open Branches", f"{int(active_branches or 0)}")

st.caption(
    "Revenue, order volume, and rating deltas use a 7-day window vs the prior 7 days. "
    "Alert and refund tiles show current queue size only."
)

st.markdown("<br>", unsafe_allow_html=True)


col1, col2 = st.columns([1.6, 1])
with col1:
    if db.revenue_ledger_available():
        rev_brand = db.query_ex("""
            SELECT bd.name AS brand,
                   ROUND(SUM(
                       CASE
                           WHEN r.txn_type = 'order_revenue' THEN ABS(r.amount)
                           WHEN r.txn_type IN ('po_expense', 'other_expense') THEN -ABS(r.amount)
                           ELSE r.amount
                       END
                   ), 0) AS revenue
            FROM Revenue r
            JOIN Branch br ON r.branch_id = br.branch_id
            JOIN Brand bd  ON br.brand_id = bd.brand_id
            WHERE (:branch_id IS NULL OR r.branch_id = :branch_id)
            GROUP BY bd.name
            ORDER BY revenue DESC
        """, {"branch_id": None if is_admin else int(branch_id or 0)})
    else:
        rev_brand = db.query_ex("""
            SELECT bd.name AS brand, ROUND(SUM(o.total_amount),0) AS revenue
            FROM `Order` o
            JOIN Branch br ON o.branch_id=br.branch_id
            JOIN Brand bd  ON br.brand_id=bd.brand_id
            WHERE o.status='delivered'
              AND (:branch_id IS NULL OR o.branch_id = :branch_id)
            GROUP BY bd.name ORDER BY revenue DESC
        """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not rev_brand.ok:
        db_error("Could not load revenue-by-brand chart.", rev_brand.error or "")
    elif not rev_brand.empty:
        st.plotly_chart(charts.hbar(rev_brand.dataframe, x="revenue", y="brand",
                                    title="Revenue by Brand (PKR)"),
                        use_container_width=True)

with col2:
    status_dist = db.query_ex(
        """
        SELECT status, COUNT(*) AS cnt
        FROM `Order`
        WHERE (:branch_id IS NULL OR branch_id = :branch_id)
        GROUP BY status
        """,
        {"branch_id": None if is_admin else int(branch_id or 0)},
    )
    if not status_dist.ok:
        db_error("Could not load order status distribution.", status_dist.error or "")
    elif not status_dist.empty:
        st.plotly_chart(charts.pie(status_dist.dataframe, names="status", values="cnt",
                                   title="Orders by Status"),
                        use_container_width=True)


col3, col4 = st.columns([1.6, 1])
with col3:
    if db.revenue_ledger_available():
        daily = db.query_ex("""
            SELECT d.day,
                   COALESCE((
                       SELECT ROUND(SUM(
                           CASE
                               WHEN r.txn_type = 'order_revenue' THEN ABS(r.amount)
                               WHEN r.txn_type IN ('po_expense', 'other_expense') THEN -ABS(r.amount)
                               ELSE r.amount
                           END
                       ), 0)
                       FROM Revenue r
                       WHERE DATE(r.created_at) = d.day
                         AND (:branch_id IS NULL OR r.branch_id = :branch_id)
                   ), 0) AS revenue,
                   COALESCE((
                       SELECT COUNT(*)
                       FROM `Order` o
                       WHERE DATE(o.placed_at) = d.day
                         AND (:branch_id IS NULL OR o.branch_id = :branch_id)
                   ), 0) AS orders
            FROM (
                SELECT DATE(created_at) AS day FROM Revenue
                UNION
                SELECT DATE(placed_at) AS day FROM `Order`
            ) d
            ORDER BY d.day
        """, {"branch_id": None if is_admin else int(branch_id or 0)})
    else:
        daily = db.query_ex("""
            SELECT DATE(placed_at) AS day, ROUND(SUM(total_amount),0) AS revenue,
                   COUNT(*) AS orders
            FROM `Order`
            WHERE status='delivered'
              AND (:branch_id IS NULL OR branch_id = :branch_id)
            GROUP BY DATE(placed_at) ORDER BY day
        """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not daily.ok:
        db_error("Could not load daily revenue trend.", daily.error or "")
    elif not daily.empty:
        dd = daily.dataframe.copy()
        dd["day"] = dd["day"].astype(str)
        st.plotly_chart(charts.line(dd, x="day", y=["revenue","orders"],
                                    title="Daily Revenue & Orders"),
                        use_container_width=True)

with col4:
    if db.revenue_ledger_available():
        branch_rev = db.query_ex("""
            SELECT br.name AS branch,
                   ROUND(SUM(
                       CASE
                           WHEN r.txn_type = 'order_revenue' THEN ABS(r.amount)
                           WHEN r.txn_type IN ('po_expense', 'other_expense') THEN -ABS(r.amount)
                           ELSE r.amount
                       END
                   ), 0) AS revenue
            FROM Revenue r
            JOIN Branch br ON r.branch_id = br.branch_id
            WHERE (:branch_id IS NULL OR r.branch_id = :branch_id)
            GROUP BY br.name
            ORDER BY revenue DESC
            LIMIT 8
        """, {"branch_id": None if is_admin else int(branch_id or 0)})
    else:
        branch_rev = db.query_ex("""
            SELECT br.name AS branch, ROUND(SUM(o.total_amount),0) AS revenue
            FROM `Order` o JOIN Branch br ON o.branch_id=br.branch_id
            WHERE o.status='delivered'
              AND (:branch_id IS NULL OR o.branch_id = :branch_id)
            GROUP BY br.name ORDER BY revenue DESC LIMIT 8
        """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not branch_rev.ok:
        db_error("Could not load top branches chart.", branch_rev.error or "")
    elif not branch_rev.empty:
        fig = charts.bar(branch_rev.dataframe, x="branch", y="revenue", title="Top Branches")
        fig.update_xaxes(tickangle=35)
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")


col5, col6 = st.columns([1.5, 1])
with col5:
    st.markdown("##### Recent Orders")
    recent = db.query_ex("""
        SELECT o.order_id, c.full_name AS customer, br.name AS branch,
               o.status, o.total_amount,
               CASE
                   WHEN o.placed_at IS NULL THEN COALESCE(o.updated_at, NOW())
                   WHEN o.placed_at > DATE_ADD(NOW(), INTERVAL 2 MINUTE) THEN COALESCE(o.updated_at, NOW())
                   ELSE o.placed_at
               END AS recent_at
        FROM `Order` o
        JOIN Customer c ON o.customer_id=c.customer_id
        JOIN Branch br  ON o.branch_id=br.branch_id
        WHERE (:branch_id IS NULL OR o.branch_id = :branch_id)
        ORDER BY recent_at DESC
        LIMIT 12
    """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not recent.ok:
        db_error("Could not load recent orders.", recent.error or "")
    elif not recent.empty:
        display = recent.dataframe.copy()
        display["recent_at"] = pd.to_datetime(display["recent_at"])
        
        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True,
            column_order=["order_id", "customer", "branch", "status", "total_amount", "recent_at"],
            column_config={
                "order_id": st.column_config.NumberColumn("#", format="%d"),
                "customer": "Customer",
                "branch": "Branch",
                "status": st.column_config.TextColumn("Status"),
                "total_amount": st.column_config.NumberColumn("Amount", format="PKR %d"),
                "recent_at": st.column_config.DatetimeColumn("Time", format="D MMM YYYY, h:mm a"),
            }
        )

with col6:
    st.markdown("##### Inventory Alerts")
    alerts = db.query_ex("""
    SELECT br.name AS branch, i.name AS ingredient,
           inv.quantity_on_hand AS qty, inv.reorder_level AS reorder,
           inv.reorder_quantity
    FROM Inventory inv
    JOIN Branch br    ON inv.branch_id=br.branch_id
    JOIN Ingredient i ON inv.ingredient_id=i.ingredient_id
    WHERE inv.alert_triggered=1 AND inv.alert_resolved=0
      AND (:branch_id IS NULL OR inv.branch_id = :branch_id)
    ORDER BY inv.alerted_at DESC
    """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not alerts.ok:
        db_error("Could not load inventory alerts.", alerts.error or "")
    elif alerts.empty:
        st.success("No active inventory alerts.")
    else:
        for _, row in alerts.dataframe.iterrows():
            shortage = max(float(row["reorder_quantity"]) - float(row["qty"]), 0)
            alert_card(
                title=row["ingredient"],
                subtitle=row["branch"],
                detail=f"On hand: {row['qty']}  ·  Short by: {shortage:.1f}"
            )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("##### Pending Actions")
    pending_a = db.query_ex("""
        SELECT 'Order'AS type, order_id AS ref_id, status, placed_at AS ts
        FROM `Order`
        WHERE status IN ('pending','confirmed','preparing')
          AND (:branch_id IS NULL OR branch_id = :branch_id)
        UNION ALL
        SELECT 'Refund', r.refund_id, r.status, r.created_at
        FROM Refund r
        JOIN Payment p ON p.payment_id = r.payment_id
        JOIN `Order` o ON o.order_id = p.order_id
        WHERE r.status='pending'
          AND (:branch_id IS NULL OR o.branch_id = :branch_id)
        ORDER BY ts ASC LIMIT 8
    """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not pending_a.ok:
        db_error("Could not load pending actions.", pending_a.error or "")
    elif not pending_a.empty:
        for _, row in pending_a.dataframe.iterrows():
            pending_action_card(
                action_type=row['type'],
                ref_id=str(row['ref_id']),
                status=row['status']
            )


st.markdown("---")
col7, col8, col9 = st.columns(3)

with col7:
    pay = db.query_ex("""
        SELECT p.method, COUNT(*) AS cnt, ROUND(SUM(p.amount),0) AS total
        FROM Payment p
        JOIN `Order` o ON o.order_id = p.order_id
        WHERE p.status='completed'
          AND (:branch_id IS NULL OR o.branch_id = :branch_id)
        GROUP BY p.method
    """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not pay.ok:
        db_error("Could not load payment mix.", pay.error or "")
    elif not pay.empty:
        st.plotly_chart(charts.pie(pay.dataframe, names="method", values="cnt",
                                   title="Payment Methods"),
                        use_container_width=True)

with col8:
    top_items = db.query_ex("""
        SELECT mi.name AS item, SUM(oi.quantity) AS sold
        FROM Order_Item oi
        JOIN Menu_Item mi ON oi.item_id=mi.item_id
        JOIN `Order` o ON o.order_id = oi.order_id
        WHERE (:branch_id IS NULL OR o.branch_id = :branch_id)
        GROUP BY mi.name ORDER BY sold DESC LIMIT 8
    """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not top_items.ok:
        db_error("Could not load top-selling items.", top_items.error or "")
    elif not top_items.empty:
        st.plotly_chart(charts.hbar(top_items.dataframe, x="sold", y="item",
                                    title="Top-Selling Items"),
                        use_container_width=True)

with col9:
    courier_perf = db.query_ex("""
        SELECT u.full_name AS courier, COUNT(d.delivery_id) AS deliveries,
               ROUND(cr.rating,2) AS rating
        FROM Courier cr
        JOIN User u ON cr.user_id=u.user_id
        LEFT JOIN Delivery d ON d.courier_id=cr.courier_id AND d.status='delivered'
        LEFT JOIN `Order` o ON o.order_id = d.order_id
        WHERE (:branch_id IS NULL OR o.branch_id = :branch_id OR o.order_id IS NULL)
        GROUP BY cr.courier_id, u.full_name, cr.rating
        ORDER BY deliveries DESC
    """, {"branch_id": None if is_admin else int(branch_id or 0)})
    if not courier_perf.ok:
        db_error("Could not load courier deliveries.", courier_perf.error or "")
    elif not courier_perf.empty:
        fig = charts.bar(courier_perf.dataframe, x="courier", y="deliveries",
                         title="Courier Deliveries", color="#10B981")
        fig.update_xaxes(tickangle=35)
        st.plotly_chart(fig, use_container_width=True)
