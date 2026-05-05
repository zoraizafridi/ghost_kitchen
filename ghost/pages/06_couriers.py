import streamlit as st



import pandas as pd
import sys
import os


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import database as db
import charts
from auth_manager import require_auth
from config import REFRESH
from styles import status_badge, section_header, inject_css
from streamlit_autorefresh import st_autorefresh
from ui_helpers import db_error

st_autorefresh(interval=REFRESH["COURIERS_MS"], key="couriers_autorefresh")

import courier_assignment as ca

auth_name, role, branch_id, _auth_uid = require_auth()
inject_css()
db.sync_order_automation()
db.reconcile_courier_availability()
scope_city = st.session_state.get("auth_city")


st.sidebar.markdown("---")
show_only_active = st.sidebar.checkbox("Show Only Available Couriers", value=False)

tab1, tab2, tab3 = st.tabs(["Couriers", "Deliveries", "Performance"])


with tab1:
    courier_filters = []
    courier_params = {}
    if show_only_active:
        courier_filters.append("cr.is_available = 1")
    if role in ("manager", "courier") and scope_city:
        courier_filters.append(
            """
            EXISTS (
                SELECT 1
                FROM Courier_Zone cz2
                JOIN Zone z2 ON z2.zone_id = cz2.zone_id
                WHERE cz2.courier_id = cr.courier_id
                  AND z2.city = :scope_city
            )
            """
        )
        courier_params["scope_city"] = scope_city
    where_courier = f"WHERE {' AND '.join(courier_filters)}" if courier_filters else ""
    couriers = db.query(f"""
        SELECT cr.courier_id, u.full_name AS courier, cr.vehicle_type,
               cr.license_plate, cr.is_available, cr.rating, cr.joined_at,
               COUNT(DISTINCT cz.zone_id) AS zones,
               COUNT(d.delivery_id) AS deliveries
        FROM Courier cr
        JOIN User u ON cr.user_id=u.user_id
        LEFT JOIN Courier_Zone cz ON cz.courier_id=cr.courier_id
        LEFT JOIN Delivery d ON d.courier_id=cr.courier_id
        {where_courier}
        GROUP BY cr.courier_id, u.full_name, cr.vehicle_type,
                 cr.license_plate, cr.is_available, cr.rating, cr.joined_at
        ORDER BY cr.rating DESC
    """, courier_params)

    if not couriers.empty:
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Total Couriers",    f"{len(couriers):,}")
        m2.metric("Available Now",     f"{couriers['is_available'].sum():,}")
        m3.metric("Avg Rating",        f"{couriers['rating'].mean():.2f} / 5")
        m4.metric("Total Deliveries",  f"{couriers['deliveries'].sum():,}")
        st.markdown("<br>", unsafe_allow_html=True)

        
        def get_rating_color(r):
            if r >= 4.5: return "#10B981"
            if r >= 3.5: return "#F59E0B"
            return "#EF4444"             

        couriers["rating_color"] = couriers["rating"].apply(get_rating_color)

        display = couriers.copy()
        display["is_available"] = display["is_available"].apply(
            lambda x: '<span style="color:#10B981;font-weight:600">Available</span>'
                      if x else '<span style="color:#EF4444;font-weight:600">Busy</span>'
        )
        display["rating"] = display["rating"].apply(lambda x: f"{x:.1f} / 5")
        display["joined_at"] = pd.to_datetime(display["joined_at"]).dt.strftime("%d %b %Y")
        st.markdown(
            '<div style="overflow-x:auto;font-family:var(--mono);font-size:11.5px;">'
            + display.rename(columns={
                "courier_id":"ID","courier":"Name","vehicle_type":"Vehicle",
                "license_plate":"Plate","is_available":"Status","rating":"Rating",
                "joined_at":"Joined","zones":"Zones","deliveries":"Deliveries"
            })[["ID","Name","Vehicle","Plate","Status","Rating","Zones","Deliveries","Joined"]
             ].to_html(escape=False, index=False, classes="")
            + "</div>",
            unsafe_allow_html=True,
        )


with tab2:
    st.markdown("### Batch Delivery Overview")
    
    
    batch_summary = db.query("""
        SELECT 
            u.full_name AS courier,
            z.city,
            COUNT(d.delivery_id) AS orders_in_batch,
            MIN(d.assigned_at) AS batch_started,
            GROUP_CONCAT(d.order_id) AS order_ids
        FROM Delivery d
        JOIN Courier c ON d.courier_id = c.courier_id
        JOIN User u ON c.user_id = u.user_id
        JOIN `Order` o ON d.order_id = o.order_id
        JOIN Customer_Address ca ON o.address_id = ca.address_id
        JOIN Zone z ON ca.zone_id = z.zone_id
        WHERE d.status IN ('assigned', 'picked_up')
          AND (:scope_city IS NULL OR z.city = :scope_city)
        GROUP BY d.courier_id, z.city, u.full_name
        ORDER BY batch_started DESC
    """, {"scope_city": scope_city if role in ("manager", "courier") else None})
    
    if not batch_summary.empty:
        for _, batch in batch_summary.iterrows():
            col_city, col_orders, col_status = st.columns([2, 1, 1.5])
            with col_city:
                st.write(f"**{batch['courier']}** • {batch['city']}")
            with col_orders:
                st.write(f"**{int(batch['orders_in_batch'])} orders**")
            with col_status:
                st.write(f"Started: {pd.to_datetime(batch['batch_started']).strftime('%H:%M')}")
    else:
        st.info("No active batch deliveries at the moment.")
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### All Deliveries")
    
    f1, f2 = st.columns(2)
    with f1:
        d_status_opts = ["All","assigned","picked_up","delivered","failed"]
        sel_dstatus   = st.selectbox("Delivery Status", d_status_opts)
    with f2:
        courier_names = db.query("""
            SELECT cr.courier_id, u.full_name
            FROM Courier cr
            JOIN User u ON cr.user_id=u.user_id
            WHERE (
                :scope_city IS NULL
                OR EXISTS (
                    SELECT 1
                    FROM Courier_Zone cz2
                    JOIN Zone z2 ON z2.zone_id = cz2.zone_id
                    WHERE cz2.courier_id = cr.courier_id
                      AND z2.city = :scope_city
                )
            )
            ORDER BY u.full_name
        """, {"scope_city": scope_city if role in ("manager", "courier") else None})
        c_map = {"All": None}
        if not courier_names.empty:
            c_map.update(dict(zip(courier_names["full_name"], courier_names["courier_id"])))
        sel_c = st.selectbox("Courier", list(c_map.keys()))

    where_clauses = ["1=1"]
    params = {}
    if sel_dstatus != "All":
        where_clauses.append("d.status = :status")
        params["status"] = sel_dstatus
    if c_map[sel_c] is not None:
        where_clauses.append("d.courier_id = :courier_id")
        params["courier_id"] = int(c_map[sel_c])
    if role in ("manager", "courier") and scope_city:
        where_clauses.append("z.city = :scope_city")
        params["scope_city"] = scope_city

    deliveries_out = db.query_ex(f"""
        SELECT d.delivery_id, o.order_id, u.full_name AS courier,
               c.full_name AS customer, d.status,
               d.assigned_at, d.picked_up_at, d.delivered_at,
               CASE
                   WHEN d.delivered_at IS NULL THEN NULL
                   WHEN d.delivered_at < d.assigned_at THEN NULL
                   ELSE TIMESTAMPDIFF(MINUTE, d.assigned_at, d.delivered_at)
               END AS total_min
        FROM Delivery d
        JOIN `Order` o  ON d.order_id=o.order_id
        JOIN Customer c ON o.customer_id=c.customer_id
        JOIN Customer_Address ca ON o.address_id = ca.address_id
        JOIN Zone z ON ca.zone_id = z.zone_id
        JOIN Courier cr ON d.courier_id=cr.courier_id
        JOIN User u     ON cr.user_id=u.user_id
        WHERE {db.build_where_clause(where_clauses)}
        ORDER BY d.assigned_at DESC LIMIT 100
    """, params)
    if not deliveries_out.ok:
        db_error("Could not load deliveries (database error).", deliveries_out.error or "", stop=True)
    deliveries = deliveries_out.dataframe

    if deliveries.empty:
        st.info("No deliveries found.")
    else:
        display = deliveries.copy()
        display["status"]       = display["status"].apply(status_badge)
        display["assigned_at"]  = pd.to_datetime(display["assigned_at"]).dt.strftime("%d %b %H:%M")
        display["delivered_at"] = display["delivered_at"].apply(
            lambda x: pd.to_datetime(x).strftime("%d %b %H:%M") if pd.notna(x) else "—"
        )
        display["total_min"] = display["total_min"].apply(
            lambda x: f"{int(x)} min"if pd.notna(x) else "—"
        )
        st.markdown(
            f'<div style="overflow-x:auto;font-family:var(--mono);font-size:11.5px;">'
            + display.rename(columns={
                "delivery_id":"#","order_id":"Order","courier":"Courier",
                "customer":"Customer","status":"Status","assigned_at":"Assigned",
                "delivered_at":"Delivered","total_min":"Duration"
            })[["#","Order","Courier","Customer","Status","Assigned","Delivered","Duration"]
             ].to_html(escape=False, index=False, classes="")
            + "</div>",
            unsafe_allow_html=True,
        )


with tab3:
    
    perf = db.query("""
        SELECT u.full_name AS courier, cr.vehicle_type, cr.rating,
               COUNT(d.delivery_id) AS total,
               SUM(CASE WHEN d.status='delivered'THEN 1 ELSE 0 END) AS completed,
               SUM(CASE WHEN d.status='failed'   THEN 1 ELSE 0 END) AS failed,
               ROUND(AVG(
                   CASE
                       WHEN d.delivered_at IS NULL OR d.picked_up_at IS NULL THEN NULL
                       WHEN d.delivered_at < d.picked_up_at THEN NULL
                       ELSE TIMESTAMPDIFF(MINUTE, d.picked_up_at, d.delivered_at)
                   END
               ),1) AS avg_min,
               ROUND((SUM(CASE WHEN d.status='delivered'THEN 1 ELSE 0 END) / NULLIF(COUNT(d.delivery_id), 0)) * 100, 1) AS success_rate
        FROM Courier cr
        JOIN User u ON cr.user_id=u.user_id
        LEFT JOIN Delivery d ON d.courier_id=cr.courier_id
        WHERE (
            :scope_city IS NULL
            OR EXISTS (
                SELECT 1
                FROM Courier_Zone cz2
                JOIN Zone z2 ON z2.zone_id = cz2.zone_id
                WHERE cz2.courier_id = cr.courier_id
                  AND z2.city = :scope_city
            )
        )
        GROUP BY cr.courier_id, u.full_name, cr.vehicle_type, cr.rating
        ORDER BY completed DESC
    """, {"scope_city": scope_city if role in ("manager", "courier") else None})

    if not perf.empty:
        
        def get_rating_color(r):
            if r >= 4.5: return "#10B981"
            if r >= 3.5: return "#F59E0B"
            return "#EF4444"             
        
        perf["rating_color"] = perf["rating"].apply(get_rating_color)

        pa, pb = st.columns(2)
        with pa:
            
            import plotly.express as px
            fig = px.bar(perf, x="courier", y="completed", color="rating_color",
                         color_discrete_map={c:c for c in perf["rating_color"].unique()},
                         title="Completed Deliveries (Colored by Rating)")
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        with pb:
            
            fig_bubble = px.scatter(perf, x="completed", y="rating", size="total", 
                                    hover_name="courier", color="rating_color",
                                    color_discrete_map={c:c for c in perf["rating_color"].unique()},
                                    title="Rating vs. Volume (Bubble Size = Total)")
            st.plotly_chart(fig_bubble, use_container_width=True)

        st.markdown("---")
        ca, cb = st.columns(2)
        with ca:
            st.plotly_chart(
                charts.bar(perf, x="courier", y="avg_min",
                           title="Avg Trip Duration (Pick-up to Drop-off)", color="#6366F1"),
                use_container_width=True,
            )
        with cb:
             st.plotly_chart(
                charts.bar(perf, x="courier", y="success_rate",
                           title="Success Rate (%)", color="#F5B7A1"),
                use_container_width=True,
            )

        perf_display = perf.copy()
        perf_display["rating"]  = perf_display["rating"].apply(lambda x: f"{x:.1f} / 5")
        perf_display["avg_min"] = perf_display["avg_min"].apply(lambda x: f"{x} min"if pd.notna(x) else "—")
        perf_display["success_rate"] = perf_display["success_rate"].apply(lambda x: f"{x}%")
        st.dataframe(perf_display.drop(columns=["rating_color"]), use_container_width=True, hide_index=True)
