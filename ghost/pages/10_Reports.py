import streamlit as st



import pandas as pd
import sys
import os


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import database as db
import charts
from auth_manager import require_auth
from styles import inject_css
from ui_helpers import section_title, info_card, db_error

auth_name, role, branch_id, _auth_uid = require_auth()
inject_css()
is_admin = role == "admin"
scope_branch_id = None if is_admin else int(branch_id or 0)

power_bi_url = os.getenv("POWER_BI_EMBED_URL", "").strip()
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Branch KPIs", "Courier KPIs", "Inventory", "Customer", "Advanced Analytics"])


with tab5:
    if power_bi_url:
        st.markdown(
            f"""
            <div style="background:var(--bg2); border-radius:12px; padding:10px; box-shadow:0 12px 40px rgba(0,0,0,0.6);">
                <iframe title="Power BI Dashboard" width="100%" height="700"
                src="{power_bi_url}" frameborder="0" allowFullScreen="true"></iframe>
            </div>
            """,
            unsafe_allow_html=True
        )
        info_card("Embedded Power BI dashboard is active.")
    else:
        info_card("Power BI embed URL not configured. Showing built-in advanced analytics.")
        net_by_day = db.query(
            """
            SELECT DATE(created_at) AS day,
                   ROUND(SUM(
                       CASE
                           WHEN txn_type = 'order_revenue' THEN ABS(amount)
                           WHEN txn_type IN ('po_expense','other_expense') THEN -ABS(amount)
                           ELSE amount
                       END
                   ), 0) AS net_revenue
            FROM Revenue
            WHERE (:branch_id IS NULL OR branch_id = :branch_id)
            GROUP BY DATE(created_at)
            ORDER BY day
            """
        , {"branch_id": scope_branch_id if not is_admin else None}) if db.revenue_ledger_available() else pd.DataFrame()

        if not net_by_day.empty:
            net_by_day["day"] = net_by_day["day"].astype(str)
            st.plotly_chart(
                charts.line(net_by_day, x="day", y=["net_revenue"], title="Daily Net Revenue (PKR)"),
                use_container_width=True,
            )
            st.dataframe(net_by_day, use_container_width=True, hide_index=True)
        else:
            st.warning("Revenue ledger not available yet. Run migrations to unlock advanced net analytics.")


with tab1:
    branch_kpi = db.query_ex(
        """
        SELECT br.name AS branch,
               COUNT(o.order_id) AS orders,
               SUM(CASE WHEN o.status='delivered'THEN 1 ELSE 0 END) AS completed,
               ROUND(SUM(o.total_amount),0) AS revenue,
               ROUND(AVG(o.total_amount),0) AS avg_order_value,
               ROUND(SUM(o.discount_amt),0) AS discounts_given
        FROM Branch br
        LEFT JOIN `Order` o ON o.branch_id = br.branch_id
        WHERE (:branch_id IS NULL OR br.branch_id = :branch_id)
        GROUP BY br.branch_id, br.name
        ORDER BY revenue DESC
        """
        ,
        {"branch_id": scope_branch_id if not is_admin else None},
    )
    if not branch_kpi.ok:
        db_error("Could not load branch KPIs.", branch_kpi.error or "")
    elif not branch_kpi.empty:
        bdf = branch_kpi.dataframe
        st.plotly_chart(charts.bar(bdf, x="branch", y="revenue", title="Revenue by Branch (PKR)"), use_container_width=True)
        st.download_button(
            "Download Branch KPI CSV",
            data=bdf.to_csv(index=False).encode("utf-8"),
            file_name="branch_kpis.csv",
            mime="text/csv",
            use_container_width=True,
        )
        disp = bdf.copy()
        disp["revenue"] = disp["revenue"].fillna(0).apply(lambda x: f"PKR {x:,.0f}")
        disp["avg_order_value"] = disp["avg_order_value"].fillna(0).apply(lambda x: f"PKR {x:,.0f}")
        st.dataframe(disp, use_container_width=True, hide_index=True)

    if db.reporting_views_available():
        daily = db.query_ex(
            """
            SELECT branch_name, revenue_day, completed_orders, orders_placed, delivered_revenue_pkr
            FROM v_branch_daily_revenue
            WHERE (:branch_id IS NULL OR branch_id = :branch_id)
            ORDER BY revenue_day DESC, delivered_revenue_pkr DESC
            LIMIT 200
            """
            ,
            {"branch_id": scope_branch_id if not is_admin else None},
        )
        if daily.ok and not daily.empty:
            st.subheader("Daily delivered revenue (view `v_branch_daily_revenue`)")
            dd = daily.dataframe.copy()
            dd["revenue_day"] = dd["revenue_day"].astype(str)
            st.plotly_chart(
                charts.line(
                    dd.head(60),
                    x="revenue_day",
                    y="delivered_revenue_pkr",
                    title="Sample: daily delivered revenue (recent rows)",
                ),
                use_container_width=True,
            )
            st.dataframe(dd.head(40), use_container_width=True, hide_index=True)


with tab2:
    if db.reporting_views_available():
        courier_kpi = db.query_ex(
            """
            SELECT courier, deliveries, completed, failed,
                   CASE WHEN avg_delivery_min < 0 THEN NULL ELSE avg_delivery_min END AS avg_delivery_min,
                   delivery_rating_avg, profile_rating
            FROM v_courier_performance
            ORDER BY completed DESC
            """
        )
    else:
        courier_kpi = db.query_ex(
            """
            SELECT u.full_name AS courier,
                   COUNT(d.delivery_id) AS deliveries,
                   SUM(CASE WHEN d.status='delivered'THEN 1 ELSE 0 END) AS completed,
                   SUM(CASE WHEN d.status='failed'THEN 1 ELSE 0 END) AS failed,
                   ROUND(AVG(
                       CASE
                           WHEN d.delivered_at IS NULL OR d.assigned_at IS NULL THEN NULL
                           WHEN d.delivered_at < d.assigned_at THEN NULL
                           ELSE TIMESTAMPDIFF(MINUTE,d.assigned_at,d.delivered_at)
                       END
                   ),1) AS avg_delivery_min,
                   COALESCE(ROUND(AVG(f.delivery_rating), 2), cr.rating) AS delivery_rating_avg,
                   cr.rating AS profile_rating
            FROM Courier cr
            JOIN User u ON cr.user_id = u.user_id
            LEFT JOIN Delivery d ON d.courier_id = cr.courier_id
            LEFT JOIN Feedback f ON f.order_id = d.order_id
            GROUP BY cr.courier_id, u.full_name, cr.rating
            ORDER BY completed DESC
            """
        )
    if not courier_kpi.ok:
        db_error("Could not load courier KPIs.", courier_kpi.error or "")
    elif not courier_kpi.empty:
        cdf = courier_kpi.dataframe
        if db.reporting_views_available():
            st.caption("Courier KPIs use view `v_courier_performance`.")
        st.plotly_chart(charts.bar(cdf, x="courier", y="completed", title="Deliveries per Courier", color="#10B981"), use_container_width=True)
        st.download_button(
            "Download Courier KPI CSV",
            data=cdf.to_csv(index=False).encode("utf-8"),
            file_name="courier_kpis.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.dataframe(cdf, use_container_width=True, hide_index=True)


with tab3:
    section_title("Inventory Signals")
    low_stock = db.query("""
        SELECT br.name AS branch, i.name AS ingredient, inv.quantity_on_hand, inv.reorder_level
        FROM Inventory inv
        JOIN Branch br ON inv.branch_id = br.branch_id
        JOIN Ingredient i ON inv.ingredient_id = i.ingredient_id
        WHERE inv.quantity_on_hand <= inv.reorder_level
          AND (:branch_id IS NULL OR inv.branch_id = :branch_id)
        ORDER BY (inv.reorder_level - inv.quantity_on_hand) DESC
        LIMIT 20
    """, {"branch_id": scope_branch_id if not is_admin else None})
    if not low_stock.empty:
        st.subheader("Low Stock Items")
        st.dataframe(low_stock, use_container_width=True, hide_index=True)
    else:
        st.success("All items are currently above reorder levels.")
        
    st.markdown("---")
    st.subheader("Inventory Overview")
    all_inv = db.query("""
        SELECT br.name AS branch, i.name AS ingredient, inv.quantity_on_hand, inv.reorder_level, i.unit
        FROM Inventory inv
        JOIN Branch br ON inv.branch_id = br.branch_id
        JOIN Ingredient i ON inv.ingredient_id = i.ingredient_id
        WHERE (:branch_id IS NULL OR inv.branch_id = :branch_id)
        ORDER BY br.name, i.name
    """, {"branch_id": scope_branch_id if not is_admin else None})
    if not all_inv.empty:
        st.dataframe(all_inv, use_container_width=True, hide_index=True)


with tab4:
    section_title("Customer Value")
    cust_lifetime = db.query("""
        SELECT c.full_name, c.email, COUNT(o.order_id) AS orders,
               SUM(o.total_amount) AS total_spent,
               c.points_balance,
               COUNT(DISTINCT f.feedback_id) AS feedback_submissions,
               ROUND(AVG((f.food_rating + f.delivery_rating) / 2), 2) AS avg_feedback_score
        FROM Customer c
        LEFT JOIN `Order` o ON o.customer_id = c.customer_id AND o.status='delivered'
        LEFT JOIN Feedback f ON f.customer_id = c.customer_id
        WHERE (:branch_id IS NULL OR o.branch_id = :branch_id OR o.order_id IS NULL)
        GROUP BY c.customer_id, c.full_name, c.email, c.points_balance
        ORDER BY total_spent DESC
        LIMIT 20
    """, {"branch_id": scope_branch_id if not is_admin else None})
    if not cust_lifetime.empty:
        st.subheader("Top 20 Customers by Lifetime Spend")
        cust_lifetime["orders"] = cust_lifetime["orders"].fillna(0).astype(int)
        cust_lifetime["total_spent"] = cust_lifetime["total_spent"].fillna(0.0)
        cust_lifetime["points_balance"] = cust_lifetime["points_balance"].fillna(0).astype(int)
        cust_lifetime["expected_points"] = (cust_lifetime["total_spent"] // 100).astype(int)
        cust_lifetime["points_delta"] = cust_lifetime["points_balance"] - cust_lifetime["expected_points"]

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Loyalty Points", f"{int(cust_lifetime['points_balance'].sum()):,}")
        m2.metric("Avg Points Per Customer", f"{int(cust_lifetime['points_balance'].mean()):,}")
        snap = db.get_kpis(branch_id=branch_id, role=role)
        m3.metric(
            "Customers w/ Feedback",
            f"{int(snap.get('customers_with_feedback') or 0)} / {int(snap.get('total_customers') or 0)}",
        )

        st.dataframe(
            cust_lifetime,
            use_container_width=True,
            hide_index=True,
            column_order=[
                "full_name",
                "email",
                "orders",
                "feedback_submissions",
                "avg_feedback_score",
                "total_spent",
                "points_balance",
                "expected_points",
                "points_delta",
            ],
            column_config={
                "full_name": "Customer",
                "email": "Email",
                "orders": st.column_config.NumberColumn("Orders", format="%d"),
                "feedback_submissions": st.column_config.NumberColumn("Feedback #", format="%d"),
                "avg_feedback_score": st.column_config.NumberColumn("Avg score", format="%.2f"),
                "total_spent": st.column_config.NumberColumn("Total Spent", format="PKR %d"),
                "points_balance": st.column_config.NumberColumn("Points Balance", format="%d"),
                "expected_points": st.column_config.NumberColumn("Expected Points", format="%d"),
                "points_delta": st.column_config.NumberColumn("Delta", format="%d"),
            },
        )
