import streamlit as st
import pandas as pd
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
import charts
from styles import status_badge, section_header, inject_css
from auth_manager import require_auth
from ui_helpers import build_option_map, db_error

auth_name, role, branch_id, _auth_uid = require_auth()
inject_css()


CAN_EDIT = role in ("admin", "manager", "kitchen_staff")
CAN_ADD = role in ("admin", "manager", "kitchen_staff")
is_admin = role == "admin"

if CAN_ADD:
    tab1, tab2, tab3 = st.tabs(["All Items", "Add Item", "Analytics"])
elif CAN_EDIT:
    tab1, tab3 = st.tabs(["All Items", "Analytics"])
    tab2 = None
else:
    tab1, = st.tabs(["All Items"])
    tab2 = tab3 = None


with tab1:
    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
        brands = db.query(
            """
            SELECT bd.brand_id,
                   bd.name,
                   k.name AS kitchen,
                   MIN(br.name) AS branch
            FROM Brand bd
            LEFT JOIN Kitchen k ON k.kitchen_id = bd.kitchen_id
            LEFT JOIN Branch br ON br.brand_id = bd.brand_id
            WHERE bd.status = 'active'
              AND (:branch_id IS NULL OR br.branch_id = :branch_id)
            GROUP BY bd.brand_id, bd.name, k.name
            ORDER BY bd.name, k.name, branch
            """,
            {"branch_id": None if is_admin else int(branch_id or 0)},
        )

        brand_map = build_option_map(
            brands,
            "name",
            "brand_id",
            include_all_label="All",
            context_keys=("branch", "kitchen"),
        )
        sel_brand = st.selectbox("Brand", list(brand_map.keys()))
    with fc2:
        cats = db.get_categories()
        cat_map = {"All": None}
        if not cats.empty:
            cat_map.update(dict(zip(cats["name"], cats["category_id"])))
        sel_cat = st.selectbox("Category", list(cat_map.keys()))
    with fc3:
        avail_opts = {"All": None, "Available": 1, "Unavailable": 0}
        sel_avail  = st.selectbox("Availability", list(avail_opts.keys()))
    with fc4:
        search = st.text_input("Search item name", placeholder="e.g. burger…")

    where_clauses = ["1=1"]
    params = {}
    
    
    if not is_admin and branch_id is not None:
        where_clauses.append("br.branch_id = :mgr_branch")
        params["mgr_branch"] = int(branch_id)

    selected_brand_id = brand_map.get(sel_brand)
    if selected_brand_id is not None:
        where_clauses.append("bd.brand_id = :brand_id")
        params["brand_id"] = int(selected_brand_id)
    if cat_map[sel_cat] is not None:
        where_clauses.append("mi.category_id = :category_id")
        params["category_id"] = int(cat_map[sel_cat])
    if avail_opts[sel_avail] is not None:
        where_clauses.append("mi.is_available = :is_available")
        params["is_available"] = int(avail_opts[sel_avail])
    if search:
        where_clauses.append("mi.name LIKE :search")
        params["search"] = f"%{search}%"

    items_out = db.query_ex(f"""
        SELECT mi.item_id, mi.name AS item, c.name AS category,
               mi.price, mi.prep_time_min AS prep_min,
               mi.is_available, mi.status,
               m.name AS menu, br.name AS branch, bd.name AS brand
        FROM Menu_Item mi
        JOIN Category c ON mi.category_id=c.category_id
        JOIN Menu m     ON mi.menu_id=m.menu_id
        JOIN Branch br  ON m.branch_id=br.branch_id
        JOIN Brand bd   ON br.brand_id=bd.brand_id
        WHERE {db.build_where_clause(where_clauses)}
        ORDER BY bd.name, c.sort_order, mi.price
    """, params)
    if not items_out.ok:
        db_error("Could not load menu items (database error).", items_out.error or "", stop=True)
    items = items_out.dataframe

    if items.empty:
        st.info("No items match filters.")
    else:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Items",       f"{len(items):,}")
        m2.metric("Available",   f"{items['is_available'].sum():,}")
        m3.metric("Avg Price",   f"PKR {items['price'].mean():,.0f}")
        m4.metric("Price Range", f"PKR {items['price'].min():,.0f}–{items['price'].max():,.0f}")
        st.markdown("<br>", unsafe_allow_html=True)

        display = items.copy()
        
        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True,
            column_order=["item_id", "item", "category", "price", "prep_min", "is_available", "status", "branch", "brand"],
            column_config={
                "item_id": st.column_config.NumberColumn("ID", format="%d"),
                "item": "Item",
                "category": "Category",
                "price": st.column_config.NumberColumn("Price", format="PKR %d"),
                "prep_min": st.column_config.NumberColumn("Prep (min)", format="%d"),
                "is_available": st.column_config.CheckboxColumn("Available"),
                "status": st.column_config.TextColumn("Status"),
                "branch": "Branch",
                "brand": "Brand",
                "menu": None
            }
        )

        
        if CAN_EDIT:
            st.markdown("<br>", unsafe_allow_html=True)
            section_header("Toggle Availability")
            ta, tb, tc = st.columns([1,1,1])
            with ta:
                toggle_id = st.number_input("Item ID", min_value=1, step=1)
            with tb:
                toggle_val = st.selectbox("Set to", ["Available","Unavailable"])
            with tc:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Apply", type="primary"):
                    av = 1 if toggle_val == "Available" else 0
                    status_val = "active" if av == 1 else "inactive"
                    ok = db.execute(
                        """
                        UPDATE Menu_Item mi
                        JOIN Menu m ON m.menu_id = mi.menu_id
                        SET mi.is_available = :av,
                            mi.status = :status
                        WHERE mi.item_id = :iid
                          AND (:branch_id IS NULL OR m.branch_id = :branch_id)
                        """,
                        {
                            "av": int(av),
                            "status": status_val,
                            "iid": int(toggle_id),
                            "branch_id": None if is_admin else int(branch_id or 0),
                        },
                    )
                    if ok:
                        db.log_audit_event(
                            int(_auth_uid) if _auth_uid is not None else 0,
                            "menu_item_availability_changed",
                            "Menu_Item",
                            int(toggle_id),
                            {"is_available": av},
                        )
                        st.success(f"Item #{toggle_id} set to {toggle_val}.")
                        st.rerun()
                    else:
                        st.error("Could not update item availability.")


if tab2 is not None:
    with tab2:
        section_header("Add New Menu Item")
        with st.form("add_item_form"):
            r1c1, r1c2 = st.columns(2)
            with r1c1:
                menus = db.query("""
                    SELECT m.menu_id, CONCAT(br.name,'— ',m.name) AS label
                    FROM Menu m JOIN Branch br ON m.branch_id=br.branch_id
                    WHERE m.status='active'
                      AND (:branch_id IS NULL OR m.branch_id = :branch_id)
                    ORDER BY br.name, m.name
                """, {"branch_id": None if is_admin else int(branch_id or 0)})
                menu_map = dict(zip(menus["label"], menus["menu_id"])) if not menus.empty else {}
                if menu_map:
                    sel_menu_label = st.selectbox("Menu", list(menu_map.keys()))
                else:
                    sel_menu_label = None
                    st.info("No active menus are available for this branch yet.")
            with r1c2:
                cat_list = db.query("SELECT category_id, name FROM Category ORDER BY sort_order")
                cat_map2 = dict(zip(cat_list["name"], cat_list["category_id"])) if not cat_list.empty else {}
                if cat_map2:
                    sel_cat2 = st.selectbox("Category", list(cat_map2.keys()))
                else:
                    sel_cat2 = None
                    st.info("No categories are available yet.")

            r2c1, r2c2, r2c3 = st.columns(3)
            with r2c1:
                new_name  = st.text_input("Item Name")
            with r2c2:
                new_price = st.number_input("Price (PKR)", min_value=0.0, step=10.0, value=500.0)
            with r2c3:
                new_prep  = st.number_input("Prep Time (min)", min_value=1, step=1, value=10)

            new_desc = st.text_area("Description", height=80)

            submitted = st.form_submit_button("Add Item", type="primary")
            if submitted:
                if not new_name.strip():
                    st.error("Item name is required.")
                elif sel_menu_label not in menu_map:
                    st.error("Select a valid menu.")
                elif sel_cat2 not in cat_map2:
                    st.error("Select a valid category.")
                else:
                    item_id = db.execute_get_id(
                        """
                        INSERT INTO Menu_Item
                        (menu_id, category_id, name, description, price, prep_time_min, is_available, status)
                        VALUES
                        (:menu_id, :category_id, :name, :description, :price, :prep, 1, 'active')
                        """,
                        {
                            "menu_id": int(menu_map[sel_menu_label]),
                            "category_id": int(cat_map2[sel_cat2]),
                            "name": new_name.strip(),
                            "description": new_desc.strip(),
                            "price": float(new_price),
                            "prep": int(new_prep),
                        },
                    )
                    if item_id:
                        db.log_audit_event(
                            int(_auth_uid) if _auth_uid is not None else 0,
                            "menu_item_created",
                            "Menu_Item",
                            int(item_id),
                            {"name": new_name.strip(), "menu": sel_menu_label},
                        )
                        st.success(f"'{new_name}' added successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to add item.")


if tab3 is not None:
    with tab3:
        col_a, col_b = st.columns(2)
        with col_a:
            items_by_cat = db.query("""
                SELECT c.name AS category, COUNT(mi.item_id) AS count
                FROM Menu_Item mi
                JOIN Category c ON mi.category_id=c.category_id
                JOIN Menu m ON mi.menu_id = m.menu_id
                WHERE (:branch_id IS NULL OR m.branch_id = :branch_id)
                GROUP BY c.name ORDER BY count DESC
            """, {"branch_id": None if is_admin else int(branch_id or 0)})
            if not items_by_cat.empty:
                st.plotly_chart(charts.pie(items_by_cat, names="category",
                                           values="count", title="Items by Category"),
                                use_container_width=True)

        with col_b:
            price_by_cat = db.query("""
                SELECT c.name AS category, ROUND(AVG(mi.price),0) AS avg_price
                FROM Menu_Item mi
                JOIN Category c ON mi.category_id=c.category_id
                JOIN Menu m ON mi.menu_id = m.menu_id
                WHERE mi.is_available=1
                  AND (:branch_id IS NULL OR m.branch_id = :branch_id)
                GROUP BY c.name ORDER BY avg_price DESC
            """, {"branch_id": None if is_admin else int(branch_id or 0)})
            if not price_by_cat.empty:
                st.plotly_chart(charts.bar(price_by_cat, x="category", y="avg_price",
                                           title="Avg Price by Category (PKR)"),
                                use_container_width=True)

        top_sold = db.query("""
            SELECT mi.name AS item, bd.name AS brand,
                   SUM(oi.quantity) AS sold, SUM(oi.subtotal) AS revenue
            FROM Order_Item oi
            JOIN Menu_Item mi ON oi.item_id=mi.item_id
            JOIN Menu m       ON mi.menu_id=m.menu_id
            JOIN Branch br    ON m.branch_id=br.branch_id
            JOIN Brand bd     ON br.brand_id=bd.brand_id
            WHERE (:branch_id IS NULL OR br.branch_id = :branch_id)
            GROUP BY mi.name, bd.name ORDER BY sold DESC LIMIT 15
        """, {"branch_id": None if is_admin else int(branch_id or 0)})
        if not top_sold.empty:
            top_sold["revenue"] = top_sold["revenue"].apply(lambda x: f"PKR {x:,.0f}")
            st.markdown("##### Top Selling Items")
            st.dataframe(top_sold, use_container_width=True, hide_index=True)
