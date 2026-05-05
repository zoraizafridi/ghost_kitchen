import streamlit as st
import pandas as pd
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
import charts
from styles import *
from auth_manager import require_auth
from ui_helpers import build_option_map


_, role, _, auth_user_id = require_auth()



if role not in ("admin", "manager"):
    st.warning("You don't have permission to view this page.")
    st.stop()


if role == "admin":
    tab1, tab2, tab3 = st.tabs(["Branches", "Brands & Kitchens", "Add Branch"])
else:
    tab1, tab2 = st.tabs(["Branches", "Brands & Kitchens"])
    tab3 = None  


with tab1:
    f1, f2, f3 = st.columns(3)
    with f1:
        city_opts = ["All"] + db.query(
            "SELECT DISTINCT city FROM Kitchen ORDER BY city"
        )["city"].tolist()
        sel_city = st.selectbox("City", city_opts)
    with f2:
        bstatus_opts = ["All","open","closed","suspended"]
        sel_bstatus  = st.selectbox("Status", bstatus_opts)
    with f3:
        brand_opts = ["All"] + db.query(
            "SELECT DISTINCT name FROM Brand ORDER BY name"
        )["name"].tolist()
        sel_brand = st.selectbox("Brand", brand_opts)

    where_clauses = ["1=1"]
    where_params = {}
    if sel_city != "All":
        where_clauses.append("k.city = :city")
        where_params["city"] = sel_city
    if sel_bstatus != "All":
        where_clauses.append("br.status = :status")
        where_params["status"] = sel_bstatus
    if sel_brand != "All":
        where_clauses.append("bd.name = :brand")
        where_params["brand"] = sel_brand

    if db.revenue_ledger_available():
        branches = db.query(f"""
        SELECT br.branch_id, br.name AS branch, bd.name AS brand,
               k.name AS kitchen, k.city, br.status,
               br.address, br.phone,
               TIME_FORMAT(br.opening_time,'%H:%i') AS opens,
               TIME_FORMAT(br.closing_time,'%H:%i') AS closes,
               (SELECT COUNT(*) FROM Branch_Zone bz
                WHERE bz.branch_id=br.branch_id AND bz.is_active=1) AS zones,
               COALESCE(SUM(
                   CASE
                       WHEN r.txn_type = 'order_revenue' THEN ABS(r.amount)
                       WHEN r.txn_type IN ('po_expense', 'other_expense') THEN -ABS(r.amount)
                       ELSE r.amount
                   END
               ), 0) AS revenue
        FROM Branch br
        JOIN Brand bd  ON br.brand_id=bd.brand_id
        JOIN Kitchen k ON br.kitchen_id=k.kitchen_id
        LEFT JOIN Revenue r ON r.branch_id=br.branch_id
        WHERE {db.build_where_clause(where_clauses)}
        GROUP BY br.branch_id, br.name, bd.name, k.name, k.city,
                 br.status, br.address, br.phone, br.opening_time, br.closing_time
        ORDER BY k.city, bd.name
        """, where_params)
    else:
        branches = db.query(f"""
        SELECT br.branch_id, br.name AS branch, bd.name AS brand,
               k.name AS kitchen, k.city, br.status,
               br.address, br.phone,
               TIME_FORMAT(br.opening_time,'%H:%i') AS opens,
               TIME_FORMAT(br.closing_time,'%H:%i') AS closes,
               (SELECT COUNT(*) FROM Branch_Zone bz
                WHERE bz.branch_id=br.branch_id AND bz.is_active=1) AS zones,
               COALESCE(SUM(o.total_amount),0) AS revenue
        FROM Branch br
        JOIN Brand bd  ON br.brand_id=bd.brand_id
        JOIN Kitchen k ON br.kitchen_id=k.kitchen_id
        LEFT JOIN `Order` o ON o.branch_id=br.branch_id AND o.status='delivered'
        WHERE {db.build_where_clause(where_clauses)}
        GROUP BY br.branch_id, br.name, bd.name, k.name, k.city,
                 br.status, br.address, br.phone, br.opening_time, br.closing_time
        ORDER BY k.city, bd.name
        """, where_params)

    if branches.empty:
        st.info("No branches found.")
    else:
        m1,m2,m3 = st.columns(3)
        m1.metric("Total Branches", f"{len(branches):,}")
        m2.metric("Open Now",       f"{(branches['status']=='open').sum():,}")
        m3.metric("Total Revenue",  f"PKR {branches['revenue'].sum():,.0f}")
        st.markdown("<br>", unsafe_allow_html=True)

        display = branches.copy()
        display["hours"] = display["opens"] + "– "+ display["closes"]

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True,
            column_order=["branch_id", "branch", "brand", "city", "status", "hours", "zones", "revenue"],
            column_config={
                "branch_id": st.column_config.NumberColumn("ID", format="%d"),
                "branch": "Branch",
                "brand": "Brand",
                "kitchen": "Kitchen",
                "city": "City",
                "status": st.column_config.TextColumn("Status"),
                "hours": "Hours",
                "zones": st.column_config.NumberColumn("Zones", format="%d"),
                "revenue": st.column_config.NumberColumn("Revenue", format="PKR %d"),
                "opens": None,
                "closes": None,
                "address": None,
                "phone": None
            }
        )

        st.plotly_chart(
            charts.hbar(
                branches.sort_values("revenue", ascending=False).head(12),
                x="revenue", y="branch", title="Revenue by Branch (PKR)"
            ),
            use_container_width=True,
        )


with tab2:
    c1, c2 = st.columns(2)
    with c1:
        section_header("Kitchens")
        kitchens = db.query("""
            SELECT k.kitchen_id, k.name, k.city, k.status,
                   COUNT(br.branch_id) AS branches
            FROM Kitchen k
            LEFT JOIN Branch br ON br.kitchen_id=k.kitchen_id
            GROUP BY k.kitchen_id, k.name, k.city, k.status
            ORDER BY k.city
        """)
        if not kitchens.empty:
            st.dataframe(
                kitchens,
                use_container_width=True,
                hide_index=True,
                column_order=["kitchen_id", "name", "city", "status", "branches"],
                column_config={
                    "kitchen_id": st.column_config.NumberColumn("ID", format="%d"),
                    "name": "Kitchen",
                    "city": "City",
                    "status": st.column_config.TextColumn("Status"),
                    "branches": st.column_config.NumberColumn("Branches", format="%d")
                }
            )

    with c2:
        section_header("Brands")
        brands_df = db.query("""
            SELECT bd.brand_id, bd.name AS brand, bd.cuisine_type,
                   k.name AS kitchen, bd.status,
                   COUNT(br.branch_id) AS branches
            FROM Brand bd
            JOIN Kitchen k ON bd.kitchen_id=k.kitchen_id
            LEFT JOIN Branch br ON br.brand_id=bd.brand_id
            GROUP BY bd.brand_id, bd.name, bd.cuisine_type, k.name, bd.status
            ORDER BY bd.name
        """)
        if not brands_df.empty:
            st.dataframe(
                brands_df,
                use_container_width=True,
                hide_index=True,
                column_order=["brand_id", "brand", "cuisine_type", "kitchen", "status", "branches"],
                column_config={
                    "brand_id": st.column_config.NumberColumn("ID", format="%d"),
                    "brand": "Brand",
                    "cuisine_type": "Cuisine",
                    "kitchen": "Kitchen",
                    "status": st.column_config.TextColumn("Status"),
                    "branches": st.column_config.NumberColumn("Branches", format="%d")
                }
            )


if tab3 is not None:
    with tab3:
        section_header("Create New Branch")
        with st.form("add_branch_form"):
            r1, r2 = st.columns(2)
            with r1:
                all_brands = db.query(
                    """
                    SELECT bd.brand_id, bd.name, k.name AS kitchen, MIN(br.name) AS branch
                    FROM Brand bd
                    LEFT JOIN Kitchen k ON k.kitchen_id = bd.kitchen_id
                    LEFT JOIN Branch br ON br.brand_id = bd.brand_id
                    WHERE bd.status = 'active'
                    GROUP BY bd.brand_id, bd.name, k.name
                    ORDER BY bd.name, k.name, branch
                    """
                )
                brd_map = build_option_map(
                    all_brands,
                    "name",
                    "brand_id",
                    context_keys=("branch", "kitchen"),
                )
                sel_brd = st.selectbox("Brand", list(brd_map.keys())) if brd_map else None
            with r2:
                all_kitchens = db.query("SELECT kitchen_id, name, city FROM Kitchen WHERE status='active' ORDER BY city, name")
                city_opts = sorted(all_kitchens["city"].dropna().astype(str).unique().tolist()) if not all_kitchens.empty else []
                sel_city = st.selectbox("City", city_opts) if city_opts else None
                kitchens_f = all_kitchens[all_kitchens["city"].astype(str) == str(sel_city)] if sel_city and not all_kitchens.empty else all_kitchens
                kit_map = dict(zip(kitchens_f["name"], kitchens_f["kitchen_id"])) if not kitchens_f.empty else {}
                sel_kit = st.selectbox("Kitchen", list(kit_map.keys())) if kit_map else None

            r3, r4 = st.columns(2)
            with r3:
                new_name    = st.text_input("Branch Name")
                new_phone   = st.text_input("Phone")
            with r4:
                new_address = st.text_area("Address", height=68)

            r5, r6 = st.columns(2)
            with r5:
                open_time  = st.time_input("Opening Time")
            with r6:
                close_time = st.time_input("Closing Time")

            if st.form_submit_button("Create Branch", type="primary"):
                if not new_name.strip() or sel_brd not in brd_map or sel_kit not in kit_map:
                    st.error("Please complete all required fields.")
                else:
                    try:
                        db.call_procedure("sp_admin_create_branch", [
                            int(brd_map[sel_brd]),
                            int(kit_map[sel_kit]),
                            new_name.strip(),
                            new_address.strip(),
                            new_phone.strip(),
                            str(open_time),
                            str(close_time),
                            0  
                        ])
                        ok = True
                    except Exception as e:
                        ok = False
                    if ok:
                        db.backfill_missing_branch_inventory()
                        db.log_audit_event(
                            int(auth_user_id) if auth_user_id is not None else 0,
                            "branch_created",
                            "Branch",
                            None,
                            {"name": new_name.strip(), "brand": sel_brd, "kitchen": sel_kit},
                        )
                        st.success(f"Branch '{new_name}' created!")
                        st.rerun()
                    else:
                        st.error("Failed to create branch.")

with tab1:
    if role in ("admin", "manager"):
        st.markdown("---")
        section_header("Update Branch Status")
        all_br = db.query("SELECT branch_id, name, status FROM Branch ORDER BY name")
        if all_br.empty:
            st.info("No branches available to update.")
        else:
            b_map = {f"{r['name']} (current: {r['status']})": int(r["branch_id"]) for _, r in all_br.iterrows()}
            c1, c2, c3 = st.columns([2, 1, 1])
            with c1:
                sel_branch = st.selectbox("Select branch", list(b_map.keys()), key="branch_status_sel")
            with c2:
                new_status = st.selectbox("Set status", ["open", "closed", "suspended"], key="branch_status_new")
            with c3:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Apply Status", type="primary", use_container_width=True):
                    bid = b_map[sel_branch]
                    ok = db.execute("UPDATE Branch SET status = :st WHERE branch_id = :bid", {"st": new_status, "bid": int(bid)})
                    if ok:
                        db.log_audit_event(
                            int(auth_user_id) if auth_user_id is not None else 0,
                            "branch_status_changed",
                            "Branch",
                            int(bid),
                            {"status": new_status},
                        )
                        st.success("Branch status updated.")
                        st.rerun()
                    else:
                        st.error("Could not update branch status.")
