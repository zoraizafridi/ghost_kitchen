import os
import sys
from datetime import datetime

import streamlit as st
from streamlit_autorefresh import st_autorefresh

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from config import REFRESH
from ui_helpers import section_title, subtle_caption, info_card
from auth_manager import require_auth


_, role, branch_id, _ = require_auth()

if role not in ("admin", "manager"):
    st.warning("You do not have permission to view diagnostics.")
    st.stop()

if role == "manager" and not branch_id:
    st.error("Manager account is not mapped to a branch.")
    st.stop()

db.sync_order_automation()
st_autorefresh(interval=REFRESH["DIAGNOSTICS_MS"], key="diagnostics_autorefresh")
subtle_caption(f"Diagnostics · {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

scope_clause = ""
scope_params = {}
if role == "manager":
    scope_clause = " AND o.branch_id = :branch_id "
    scope_params["branch_id"] = branch_id

active_age_sql = """
    CASE
        WHEN o.placed_at IS NULL THEN 0
        WHEN o.placed_at > DATE_ADD(NOW(), INTERVAL 2 MINUTE) THEN 0
        ELSE TIMESTAMPDIFF(MINUTE, o.placed_at, NOW())
    END
"""
future_order_sql = "o.placed_at > DATE_ADD(NOW(), INTERVAL 2 MINUTE)"

tab_a, tab_b, tab_c, tab_d = st.tabs(["Overview", "Queues", "Data & DB", "Audit & errors"])

with tab_a:
    section_title("Health actions")
    a1, a2, a3 = st.columns(3)
    with a1:
        if st.button("Run order reconcile", use_container_width=True, type="primary"):
            db.run_manual_reconcile(branch_id=branch_id if role == "manager" else None)
            st.success("Order reconciliation completed.")
            st.rerun()
    with a2:
        if st.button("Run courier FIFO assignment", use_container_width=True):
            if role == "manager":
                city_df = db.query(
                    """
                    SELECT k.city
                    FROM Branch br
                    JOIN Kitchen k ON k.kitchen_id = br.kitchen_id
                    WHERE br.branch_id = :branch_id
                    LIMIT 1
                    """,
                    {"branch_id": branch_id},
                )
                city = str(city_df.iloc[0]["city"]) if not city_df.empty else None
                db.run_manual_fifo_assignment(city=city)
            else:
                db.run_manual_fifo_assignment()
            st.success("FIFO assignment completed.")
            st.rerun()
    with a3:
        if st.button("Run PO auto-receive", use_container_width=True):
            db.run_manual_auto_receive(branch_id=branch_id if role == "manager" else None)
            st.success("PO auto-receive cycle completed.")
            st.rerun()

    if role == "admin":
        st.markdown("---")
        section_title("System actions (admin)")
        s1, s2 = st.columns(2)
        with s1:
            if st.button("Reconcile courier availability", use_container_width=True):
                db.reconcile_courier_availability()
                db.log_audit_event(
                    actor_user_id=0,
                    event_type="manual_reconcile",
                    entity_type="System",
                    entity_id=0,
                    details_json={"action": "reconcile_courier_availability"},
                )
                st.success("Courier availability reconciled.")
                st.rerun()
        with s2:
            if st.button("Reconcile loyalty balances", use_container_width=True):
                db.reconcile_loyalty_balances()
                db.log_audit_event(
                    actor_user_id=0,
                    event_type="manual_reconcile",
                    entity_type="System",
                    entity_id=0,
                    details_json={"action": "reconcile_loyalty_balances"},
                )
                st.success("Loyalty balances reconciled from delivered orders.")
                st.rerun()
            if st.button("Apply schedule attendance rules", use_container_width=True):
                db.apply_staff_schedule_attendance_rules(None)
                db.log_audit_event(
                    actor_user_id=0,
                    event_type="manual_reconcile",
                    entity_type="System",
                    entity_id=0,
                    details_json={"action": "apply_staff_schedule_attendance_rules"},
                )
                st.success("Schedule attendance rules applied.")
                st.rerun()

    section_title("Live signals")
    ledger_ok = db.revenue_ledger_available()
    ping_ms = db.ping_db_ms()
    stuck_orders = db.query(
        f"""
        SELECT COUNT(*) AS cnt
        FROM `Order` o
        WHERE o.status IN ('pending','confirmed','preparing','ready','out_for_delivery')
          AND ({active_age_sql}) >= 45
          {scope_clause}
        """,
        scope_params,
    )
    unassigned = db.query(
        f"""
        SELECT COUNT(*) AS cnt
        FROM `Order` o
        LEFT JOIN Delivery d ON d.order_id = o.order_id
        WHERE o.status IN ('pending','confirmed')
          AND d.delivery_id IS NULL
          {scope_clause}
        """,
        scope_params,
    )
    pending_refunds = db.query(
        """
        SELECT COUNT(*) AS cnt
        FROM Refund r
        JOIN Payment p ON p.payment_id = r.payment_id
        JOIN `Order` o ON o.order_id = p.order_id
        WHERE r.status = 'pending'
          AND (:branch_id IS NULL OR o.branch_id = :branch_id)
        """,
        {"branch_id": branch_id if role == "manager" else None},
    )
    recent_errors = db.query(
        """
        SELECT COUNT(*) AS cnt
        FROM System_Error_Log
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
        """
    )
    kpis = db.get_kpis(branch_id=branch_id, role=role)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Revenue ledger", "Online" if ledger_ok else "Missing")
    c2.metric("DB round-trip (ms)", f"{ping_ms:.1f}" if ping_ms is not None else "—")
    c3.metric("Stuck active (45m+)", int(stuck_orders.iloc[0]["cnt"]) if not stuck_orders.empty else 0)
    c4.metric("Unassigned queue", int(unassigned.iloc[0]["cnt"]) if not unassigned.empty else 0)
    c5.metric(
        "Pending refunds",
        int(pending_refunds.iloc[0]["cnt"]) if not pending_refunds.empty else 0,
    )
    st.caption(
        f"Feedback rows: {int(kpis.get('feedback_rows') or 0):,} · "
        f"Customers w/ feedback: {int(kpis.get('customers_with_feedback') or 0):,} · "
        f"24h errors: {int(recent_errors.iloc[0]['cnt']) if not recent_errors.empty else 0}"
    )

    if role == "admin":
        manager_branch_issues = db.query(
            """
            SELECT COUNT(*) AS cnt
            FROM User u
            JOIN User_Role_Map urm ON urm.user_id = u.user_id
            JOIN Role r ON r.role_id = urm.role_id
            WHERE r.name = 'manager'
              AND (u.branch_id IS NULL OR u.branch_id = 0)
              AND u.is_active = 1
            """
        )
        issues = int(manager_branch_issues.iloc[0]["cnt"]) if not manager_branch_issues.empty else 0
        if issues > 0:
            st.error(f"{issues} manager account(s) are missing branch mapping.")
        else:
            st.success("No manager branch mapping issues found.")

with tab_b:
    section_title("Unassigned order queue")
    queue_df = db.query(
        f"""
        SELECT o.order_id, o.status, o.placed_at, br.name AS branch
        FROM `Order` o
        JOIN Branch br ON br.branch_id = o.branch_id
        LEFT JOIN Delivery d ON d.order_id = o.order_id
        WHERE o.status IN ('pending','confirmed')
          AND d.delivery_id IS NULL
          {scope_clause}
        ORDER BY o.placed_at ASC
        LIMIT 50
        """,
        scope_params,
    )
    if queue_df.empty:
        st.info("No unassigned pending/confirmed orders.")
    else:
        st.dataframe(queue_df, use_container_width=True, hide_index=True)

    section_title("Long-running active orders")
    active_df = db.query(
        f"""
        SELECT o.order_id, o.status, br.name AS branch, o.placed_at,
               ({active_age_sql}) AS age_min
        FROM `Order` o
        JOIN Branch br ON br.branch_id = o.branch_id
        WHERE o.status IN ('pending','confirmed','preparing','ready','out_for_delivery')
          AND ({active_age_sql}) >= 45
          {scope_clause}
        ORDER BY age_min DESC, o.placed_at ASC
        LIMIT 50
        """,
        scope_params,
    )
    if active_df.empty:
        st.info("No active orders are above the 45 minute stuck threshold.")
    else:
        st.dataframe(active_df, use_container_width=True, hide_index=True)

    future_df = db.query(
        f"""
        SELECT o.order_id, o.status, br.name AS branch, o.placed_at,
               TIMESTAMPDIFF(MINUTE, NOW(), o.placed_at) AS minutes_ahead
        FROM `Order` o
        JOIN Branch br ON br.branch_id = o.branch_id
        WHERE o.status IN ('pending','confirmed','preparing','ready','out_for_delivery')
          AND {future_order_sql}
          {scope_clause}
        ORDER BY o.placed_at ASC
        LIMIT 25
        """,
        scope_params,
    )
    if not future_df.empty:
        section_title("Future-dated active orders")
        st.warning(
            "These active orders have timestamps slightly in the future; they are excluded from stuck-order age until real time catches up."
        )
        st.dataframe(future_df, use_container_width=True, hide_index=True)

with tab_c:
    hc = db.get_db_health_counts()
    if not hc.empty:
        h = hc.iloc[0]
        m1, m2, m3, m4, m5, m6 = st.columns(6)
        m1.metric("Orders", f"{int(h['orders']):,}")
        m2.metric("Customers", f"{int(h['customers']):,}")
        m3.metric("Feedback", f"{int(h['feedback']):,}")
        m4.metric("Schedules", f"{int(h['schedules']):,}")
        m5.metric("Menu items", f"{int(h['menu_items']):,}")
        m6.metric("Pending refunds", f"{int(h['pending_refunds']):,}")
    branch_coverage = db.query(
        """
        SELECT br.branch_id, br.name,
               COUNT(o.order_id) AS order_cnt,
               (SELECT COUNT(*) FROM Staff_Schedule ss WHERE ss.branch_id = br.branch_id) AS schedule_cnt,
               (SELECT COUNT(*) FROM Menu m WHERE m.branch_id = br.branch_id AND m.status = 'active') AS menu_cnt
        FROM Branch br
        LEFT JOIN `Order` o ON o.branch_id = br.branch_id
        GROUP BY br.branch_id, br.name
        ORDER BY order_cnt ASC, br.name
        """
    )
    if not branch_coverage.empty:
        st.subheader("Branch coverage (orders, schedules, menus)")
        st.dataframe(branch_coverage, use_container_width=True, hide_index=True)
        low = branch_coverage[branch_coverage["order_cnt"] == 0]
        if not low.empty and role == "admin":
            st.warning(
                f"{len(low)} branch(es) have zero orders in the database. "
                "Place test orders from the customer portal or reload demo data if this is a fresh install."
            )
    info_card("Tip: use **README.md** for the canonical create-db → schema → seed → migrations sequence after a full reset.")

with tab_d:
    section_title("Recent system errors")
    err_df = db.query(
        """
        SELECT error_id, source, error_message, created_at
        FROM System_Error_Log
        ORDER BY created_at DESC
        LIMIT 25
        """
    )
    if err_df.empty:
        st.info("No system errors logged.")
    else:
        st.dataframe(err_df, use_container_width=True, hide_index=True)

    if role == "admin":
        section_title("Recent audit events")
        audit_df = db.query(
            """
            SELECT a.audit_id,
                   u.full_name AS actor,
                   a.event_type,
                   a.entity_type,
                   a.entity_id,
                   a.details_json,
                   a.created_at
            FROM Audit_Log a
            JOIN User u ON u.user_id = a.actor_user_id
            ORDER BY a.created_at DESC
            LIMIT 40
            """
        )
        if audit_df.empty:
            st.info("No audit events logged.")
        else:
            st.dataframe(audit_df, use_container_width=True, hide_index=True)
