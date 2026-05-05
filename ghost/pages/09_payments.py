import streamlit as st



import pandas as pd
import sys
import os


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import database as db
from config import REFRESH
from auth_manager import require_auth
from styles import * 
from streamlit_autorefresh import st_autorefresh
from ui_helpers import db_error

st_autorefresh(interval=REFRESH["PAYMENTS_MS"], key="payments_autorefresh")

auth_name, role, branch_id, _auth_uid = require_auth()
can_refund = role in ("admin", "manager", "cashier")
is_admin = role == "admin"
scope_branch_id = None if is_admin else int(branch_id or 0)

if role == "cashier":
    tab1, tab2 = st.tabs(["Payments", "Refunds"])
    tab3 = None
else:
    tab1, tab2, tab3 = st.tabs(["Payments", "Refunds", "Promo Codes"])


with tab1:
    payments_out = db.query_ex("""
        SELECT p.payment_id, o.order_id, c.full_name AS customer,
               p.method, p.amount, p.status, p.transaction_ref,
               DATE_FORMAT(p.paid_at, '%d %b %Y %H:%i') AS paid_at
        FROM Payment p
        JOIN `Order` o ON p.order_id = o.order_id
        JOIN Customer c ON o.customer_id = c.customer_id
        WHERE (:branch_id IS NULL OR o.branch_id = :branch_id)
        ORDER BY p.paid_at DESC
    """, {"branch_id": scope_branch_id if not is_admin else None})
    if not payments_out.ok:
        db_error("Could not load payments.", payments_out.error or "")
    else:
        payments = payments_out.dataframe
    if payments_out.ok and payments.empty:
        st.info("No payment records found.")
    elif payments_out.ok:
        payments["status"] = payments["status"].apply(status_badge)
        st.markdown(
            '<div style="overflow-x:auto;font-family:var(--mono);font-size:11.5px;">'
            + payments.rename(columns={
                "payment_id":"ID","order_id":"Order","customer":"Customer",
                "method":"Method","amount":"Amount (PKR)","status":"Status",
                "transaction_ref":"Txn Ref","paid_at":"Paid At"
            }).to_html(escape=False, index=False, classes="")
            + "</div>",
            unsafe_allow_html=True,
        )


with tab2:
    refunds_out = db.query_ex("""
        SELECT r.refund_id, r.payment_id, o.order_id, c.full_name AS customer,
               r.amount, r.reason, r.status AS status_raw,
               u.full_name AS initiated_by,
               r.created_at, r.resolved_at
        FROM Refund r
        JOIN Payment p ON r.payment_id = p.payment_id
        JOIN `Order` o ON p.order_id = o.order_id
        JOIN Customer c ON o.customer_id = c.customer_id
        JOIN User u ON r.initiated_by = u.user_id
        WHERE (:branch_id IS NULL OR o.branch_id = :branch_id)
        ORDER BY (r.status = 'pending') DESC, r.created_at DESC
    """, {"branch_id": scope_branch_id if not is_admin else None})
    if not refunds_out.ok:
        db_error("Could not load refunds.", refunds_out.error or "", stop=True)
    refunds_raw = refunds_out.dataframe

    pending_df = refunds_raw[refunds_raw["status_raw"] == "pending"] if not refunds_raw.empty else pd.DataFrame()

    if not pending_df.empty and can_refund:
        st.subheader("Pending queue")
        st.caption("Approve sends full amount to completed resolution rules; full refunds mark the payment as refunded.")
        for _, pr in pending_df.iterrows():
            c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
            with c1:
                st.write(
                    f"**#{int(pr['refund_id'])}** · Order **{int(pr['order_id'])}** · "
                    f"{pr['customer']} · PKR {float(pr['amount']):,.0f}"
                )
                st.caption(str(pr["reason"])[:220])
            with c2:
                if st.button("Approve", key=f"appr_{pr['refund_id']}", type="primary"):
                    ok, msg = db.set_refund_status(int(pr["refund_id"]), "approved", int(_auth_uid or 0))
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            with c3:
                if st.button("Reject", key=f"rej_{pr['refund_id']}"):
                    ok, msg = db.set_refund_status(int(pr["refund_id"]), "rejected", int(_auth_uid or 0))
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            with c4:
                st.write(f"_{pr['initiated_by']}_")
        st.markdown("---")
    elif not pending_df.empty and not can_refund:
        st.warning("Pending refunds exist but your role cannot resolve them.")

    refunds = refunds_raw.copy() if not refunds_raw.empty else refunds_raw
    if refunds.empty:
        st.info("No refunds found.")
    else:
        view = refunds.copy()
        view["created"] = pd.to_datetime(view["created_at"]).dt.strftime("%d %b %Y %H:%M")
        view["resolved"] = view["resolved_at"].apply(
            lambda x: pd.to_datetime(x).strftime("%d %b %Y %H:%M") if pd.notna(x) else "—"
        )
        view["status_html"] = view["status_raw"].apply(status_badge)
        html_df = view.rename(columns={
            "refund_id": "ID",
            "order_id": "Order",
            "customer": "Customer",
            "amount": "Amount",
            "reason": "Reason",
            "initiated_by": "Initiated",
        })[["ID", "Order", "Customer", "Amount", "Reason", "status_html", "Initiated", "created", "resolved"]]
        html_df.columns = ["ID", "Order", "Customer", "Amount", "Reason", "Status", "Initiated", "Created", "Resolved"]
        st.markdown(
            '<div style="overflow-x:auto;font-family:var(--mono);font-size:11.5px;">'
            + html_df.to_html(escape=False, index=False, classes="")
            + "</div>",
            unsafe_allow_html=True,
        )


if tab3 is not None:
    with tab3:
        promos_out = db.query_ex("""
            SELECT promo_id, code, discount_type, discount_value,
                   min_order_amt, max_uses, used_count,
                   DATE_FORMAT(start_date, '%d %b %Y') AS start,
                   DATE_FORMAT(end_date, '%d %b %Y') AS end,
                   is_active
            FROM Promo_Code
            ORDER BY is_active DESC, end_date ASC
        """)
        if not promos_out.ok:
            db_error("Could not load promo codes.", promos_out.error or "")
        promos = promos_out.dataframe if promos_out.ok else pd.DataFrame()
        if promos.empty:
            st.info("No promo codes found.")
        else:
            promos["is_active"] = promos["is_active"].apply(
                lambda x: '<span style="color:#10B981">Active</span>'if x else '<span style="color:#EF4444">Inactive</span>'
            )
            st.markdown(
                '<div style="overflow-x:auto;font-family:var(--mono);font-size:11.5px;">'
                + promos.rename(columns={
                    "promo_id":"ID","code":"Code","discount_type":"Type","discount_value":"Value",
                    "min_order_amt":"Min Order","max_uses":"Max Uses","used_count":"Used",
                    "start":"Start","end":"End","is_active":"Status"
                }).to_html(escape=False, index=False, classes="")
                + "</div>",
                unsafe_allow_html=True,
            )
