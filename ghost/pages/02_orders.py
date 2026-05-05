import streamlit as st



import pandas as pd
import sys
import os


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import database as db
from config import REFRESH
import charts
from auth_manager import require_auth
from styles import status_badge, section_header, inject_css
from streamlit_autorefresh import st_autorefresh
from ui_helpers import db_error


db.sync_order_automation()
st_autorefresh(interval=REFRESH["ORDERS_MS"], key="orders_autorefresh_live")

auth_name, role, branch_id, _auth_uid = require_auth()
inject_css()
scope_city = st.session_state.get("auth_city")

_db_live = db.query_ex("SELECT 1 AS _ok")
if not _db_live.ok:
    db_error(
        "Could not reach the database. Confirm MySQL is running and `DB_*` in `.env` matches your server.",
        _db_live.error or "",
        stop=True,
    )

with st.expander("Filters", expanded=True):
    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
        status_opts = ["All","pending","confirmed","preparing","ready",
                       "out_for_delivery","delivered","cancelled"]
        sel_status = st.selectbox("Status", status_opts)
    with fc2:
        branches = db.get_branches()
        branch_map = {"All": None}
        if not branches.empty:
            if role in ("manager", "cashier", "kitchen_staff") and branch_id is not None:
                branches = branches[branches["branch_id"] == branch_id]
            elif role == "courier" and scope_city:
                branches = branches[branches["city"] == scope_city]
            branch_map.update(dict(zip(branches["name"], branches["branch_id"])))
        
        sel_branch_name = st.selectbox("Branch", list(branch_map.keys()))
        sel_branch_id   = branch_map[sel_branch_name]
    with fc3:
        search = st.text_input("Customer / Order / Phone", placeholder="Search…")
    with fc4:
        col_a, col_b = st.columns(2)
        with col_a:
            date_from = st.date_input("From", value=None)
        with col_b:
            date_to   = st.date_input("To",   value=None)


where_clauses = ["1=1"]
where_params = {}


if role in ("manager", "cashier", "kitchen_staff"):
    where_clauses.append("o.branch_id = :mgr_branch")
    where_params["mgr_branch"] = branch_id
elif role == "courier" and scope_city:
    where_clauses.append("k.city = :scope_city")
    where_params["scope_city"] = scope_city

if sel_status != "All":
    where_clauses.append("o.status = :status")
    where_params["status"] = sel_status

if sel_branch_id:
    where_clauses.append("o.branch_id = :branch_id")
    where_params["branch_id"] = sel_branch_id

if search:
    where_clauses.append(
        "(c.full_name LIKE :search OR CAST(o.order_id AS CHAR) LIKE :search2 OR c.phone LIKE :search3)"
    )
    search_pattern = f"%{search}%"
    where_params["search"] = search_pattern
    where_params["search2"] = search_pattern
    where_params["search3"] = search_pattern

if date_from:
    where_clauses.append("DATE(o.placed_at) >= :date_from")
    where_params["date_from"] = date_from

if date_to:
    where_clauses.append("DATE(o.placed_at) <= :date_to")
    where_params["date_to"] = date_to


stats_query = f"""
    SELECT COUNT(*) as cnt,
           COALESCE(SUM(o.total_amount), 0) as total_val,
           COALESCE(AVG(o.total_amount), 0) as avg_val,
           COALESCE(SUM(o.discount_amt), 0) as total_disc
    FROM `Order` o
    JOIN Customer c ON o.customer_id=c.customer_id
    JOIN Branch br  ON o.branch_id=br.branch_id
    JOIN Kitchen k  ON br.kitchen_id=k.kitchen_id
    JOIN Brand bd   ON br.brand_id=bd.brand_id
    WHERE {db.build_where_clause(where_clauses)}
"""
stats_out = db.query_ex(stats_query, where_params)
if not stats_out.ok:
    db_error("Could not load order statistics (database error).", stats_out.error or "", stop=True)

stats_df = stats_out.dataframe
total_orders_count = int(stats_df.iloc[0]["cnt"]) if not stats_df.empty else 0
total_val = float(stats_df.iloc[0]["total_val"]) if not stats_df.empty else 0.0
avg_val = float(stats_df.iloc[0]["avg_val"]) if not stats_df.empty else 0.0
total_disc = float(stats_df.iloc[0]["total_disc"]) if not stats_df.empty else 0.0

PAGE_SIZE = 15
total_pages = (total_orders_count // PAGE_SIZE) + (1 if total_orders_count % PAGE_SIZE > 0 else 0)

current_page = 1
if total_pages > 0:
    st.markdown("<br>", unsafe_allow_html=True)
    pc1, pc2, pc3 = st.columns([2, 1, 2])
    with pc2:
        current_page = st.number_input(f"Page (of {total_pages})", min_value=1, max_value=total_pages, step=1)

offset = (current_page - 1) * PAGE_SIZE


query_params = dict(where_params)
query_params["limit"] = PAGE_SIZE
query_params["offset"] = offset

orders_out = db.query_ex(f"""
    SELECT o.order_id, c.full_name AS customer, c.phone,
           br.name AS branch, bd.name AS brand,
           o.status, o.subtotal, o.discount_amt, o.delivery_fee,
           o.total_amount, o.placed_at, o.notes
    FROM `Order` o
    JOIN Customer c ON o.customer_id=c.customer_id
    JOIN Branch br  ON o.branch_id=br.branch_id
    JOIN Kitchen k  ON br.kitchen_id=k.kitchen_id
    JOIN Brand bd   ON br.brand_id=bd.brand_id
    WHERE {db.build_where_clause(where_clauses)}
    ORDER BY o.placed_at DESC
    LIMIT :limit OFFSET :offset
""", query_params)
if not orders_out.ok:
    db_error("Could not load the order list (database error).", orders_out.error or "", stop=True)

orders = orders_out.dataframe


if total_orders_count > 0:
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("Matching Orders",  f"{total_orders_count:,}")
    m2.metric("Total Value",      f"PKR {total_val:,.0f}")
    m3.metric("Avg Order Value",  f"PKR {avg_val:,.0f}")
    m4.metric("Total Discounts",  f"PKR {total_disc:,.0f}")
    st.markdown("<br>", unsafe_allow_html=True)


if total_orders_count == 0:
    parts = ["No orders match the selected filters."]
    if sel_branch_id and sel_branch_name and sel_branch_name != "All":
        parts.append(f"The branch **{sel_branch_name}** may have no rows yet, or dates / status exclude all orders.")
    if date_from or date_to:
        parts.append("Try clearing the date range if you expect older demo orders.")
    if search:
        parts.append("Clear the search box to widen results.")
    st.info(" ".join(parts))
else:
    display = orders.copy()
    display["placed_at"] = pd.to_datetime(display["placed_at"])
    
    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        column_order=["order_id", "customer", "branch", "brand", "status", "total_amount", "placed_at"],
        column_config={
            "order_id": st.column_config.NumberColumn("#", format="%d"),
            "customer": "Customer",
            "branch": "Branch",
            "brand": "Brand",
            "status": st.column_config.TextColumn("Status"),
            "total_amount": st.column_config.NumberColumn("Total", format="PKR %d"),
            "placed_at": st.column_config.DatetimeColumn("Placed", format="D MMM YYYY, h:mm a"),
            "phone": None,
            "subtotal": None,
            "discount_amt": None,
            "delivery_fee": None,
            "notes": None,
        }
    )

st.markdown("---")


section_header("Order Detail")
c1, c2 = st.columns([1, 2])
with c1:
    order_id_input = st.number_input("Order ID", min_value=1, step=1, value=1)

detail_out = db.query_ex("""
    SELECT o.order_id, c.full_name AS customer, c.phone, c.email,
           br.name AS branch, bd.name AS brand, o.status,
           o.subtotal, o.discount_amt, o.delivery_fee, o.total_amount,
           o.placed_at, o.notes,
           ca.street, ca.area, ca.city,
           p.method AS payment_method, p.status AS payment_status,
           p.transaction_ref, p.paid_at
    FROM `Order` o
    JOIN Customer c        ON o.customer_id  = c.customer_id
    JOIN Branch br         ON o.branch_id    = br.branch_id
    JOIN Kitchen k         ON br.kitchen_id  = k.kitchen_id
    JOIN Brand bd          ON br.brand_id    = bd.brand_id
    JOIN Customer_Address ca ON ca.address_id = o.address_id
    LEFT JOIN Payment p    ON p.order_id     = o.order_id
    WHERE o.order_id = :oid
      AND (
        :role = 'admin'
        OR (:role IN ('manager','cashier','kitchen_staff') AND o.branch_id = :branch_id)
        OR (:role = 'courier' AND k.city = :scope_city)
      )
""", {
    "oid": order_id_input,
    "role": role,
    "branch_id": int(branch_id or 0),
    "scope_city": scope_city,
})

items_out = db.query_ex("""
    SELECT mi.name AS item, oi.quantity, oi.unit_price,
           oi.options_extra_total, oi.subtotal
    FROM Order_Item oi JOIN Menu_Item mi ON oi.item_id=mi.item_id
    WHERE oi.order_id = :oid
""", {"oid": order_id_input})

if not detail_out.ok:
    db_error("Could not load order detail.", detail_out.error or "")
elif detail_out.empty:
    st.warning("Order not found.")
else:
    if not items_out.ok:
        db_error("Could not load order line items.", items_out.error or "")
    else:
        detail = detail_out.dataframe
        items_df = items_out.dataframe
        row = detail.iloc[0]
        d1, d2, d3 = st.columns(3)

        with d1:
            st.markdown(
                f"""<div style="background:var(--bg2);border:1px solid rgba(245, 183, 161, 0.1);border-radius:10px;
                            padding:1.5rem;">
                  <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.15em;
                              color:var(--accent);margin-bottom:0.8rem;font-family:var(--serif);font-weight:700;">
                    Order Info</div>
                  <div style="font-size:0.85rem;font-family:var(--sans);">
                    <div style="color:var(--text2);margin-bottom:6px;">
                      ID: <b style="color:var(--text)">#{row['order_id']}</b></div>
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Branch: <b style="color:var(--text)">{row['branch']}</b></div>
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Brand: <b style="color:var(--text)">{row['brand']}</b></div>
                    <div style="color:var(--text2);margin-bottom:6px;display:flex;align-items:center;gap:10px;">
                      Status: {status_badge(str(row['status']))}</div>
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Placed: <b style="color:var(--text)">
                      {pd.to_datetime(row['placed_at']).strftime('%d %b %Y %H:%M')}</b></div>
                  </div></div>""",
                unsafe_allow_html=True,
            )

        with d2:
            st.markdown(
                f"""<div style="background:var(--bg2);border:1px solid rgba(245, 183, 161, 0.1);border-radius:10px;
                            padding:1.5rem;">
                  <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.15em;
                              color:var(--accent);margin-bottom:0.8rem;font-family:var(--serif);font-weight:700;">
                    Customer</div>
                  <div style="font-size:0.85rem;font-family:var(--sans);">
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Name: <b style="color:var(--text)">{row['customer']}</b></div>
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Phone: <b style="color:var(--text)">{row['phone']}</b></div>
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Address: <b style="color:var(--text)">{row['street']}, {row['area']}, {row['city']}</b></div>
                  </div></div>""",
                unsafe_allow_html=True,
            )

        with d3:
            st.markdown(
                f"""<div style="background:var(--bg2);border:1px solid rgba(245, 183, 161, 0.1);border-radius:10px;
                            padding:1.5rem;">
                  <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.15em;
                              color:var(--accent);margin-bottom:0.8rem;font-family:var(--serif);font-weight:700;">
                    Payment</div>
                  <div style="font-size:0.85rem;font-family:var(--sans);">
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Subtotal: <b style="color:var(--text)">PKR {row['subtotal']:,.0f}</b></div>
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Discount: <b style="color:var(--accent)">-PKR {row['discount_amt']:,.0f}</b></div>
                    <div style="color:var(--text2);margin-bottom:6px;">
                      Delivery: <b style="color:var(--text)">PKR {row['delivery_fee']:,.0f}</b></div>
                    <div style="color:var(--text2);margin-bottom:12px;">
                      Total: <b style="color:var(--accent);font-size:1.2rem;font-family:var(--serif);">
                      PKR {row['total_amount']:,.0f}</b></div>
                    <div style="color:var(--text2);display:flex;align-items:center;gap:8px;">
                      Method: <b style="color:var(--text)">{row['payment_method']}</b>
                      {status_badge(str(row['payment_status']))}</div>
                  </div></div>""",
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)

        if not items_df.empty:
            st.markdown("**Order Items**")
            items_df["unit_price"] = items_df["unit_price"].apply(lambda x: f"PKR {x:,.0f}")
            items_df["options_extra_total"] = items_df["options_extra_total"].apply(lambda x: f"PKR {x:,.0f}")
            items_df["subtotal"] = items_df["subtotal"].apply(lambda x: f"PKR {x:,.0f}")
            st.dataframe(items_df, use_container_width=True, hide_index=True)

        st.info(f"Order status is currently **{str(row['status']).replace('_', ' ')}** (Managed by System Automation).")
