import streamlit as st
 
 
 
import pandas as pd
import sys
import os
import importlib
from datetime import datetime, timedelta


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import database as _database
db = importlib.reload(_database)
import charts
from auth_manager import require_auth
from config import REFRESH, AUTOMATION
from styles import status_badge, section_header, alert_card
from streamlit_autorefresh import st_autorefresh


st_autorefresh(interval=REFRESH["INVENTORY_MS"], key="inventory_autorefresh")


name, role, branch_id, auth_user_id = require_auth()
is_admin = role == "admin"
scope_branch_id = None if is_admin else int(branch_id or 0)
db.backfill_missing_branch_inventory()
db.trigger_alerts_for_low_stock()

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Alerts", "Stock Levels", "Suggestions", "Purchase Orders", "Transactions"])


with tab1:
    alerts = db.query("""
        SELECT br.name AS branch, i.name AS ingredient, i.unit,
               inv.quantity_on_hand AS qty, inv.reorder_level AS reorder,
               inv.reorder_quantity, inv.alerted_at,
               inv.inventory_id
        FROM Inventory inv
        JOIN Branch br    ON inv.branch_id=br.branch_id
        JOIN Ingredient i ON inv.ingredient_id=i.ingredient_id
        WHERE inv.alert_triggered=1 AND inv.alert_resolved=0
          AND (:branch_id IS NULL OR inv.branch_id = :branch_id)
        ORDER BY inv.alerted_at DESC
    """, {"branch_id": scope_branch_id if not is_admin else None})

    if alerts.empty:
        st.success("All inventory levels are healthy. No active alerts.")
    else:
        st.markdown(
            f'<div style="background:rgba(239,68,68,0.08);border:1px solid #7f1d1d;'
            f'border-left:3px solid #EF4444;border-radius:6px;padding:0.7rem 1rem;'
            f'margin-bottom:1rem;font-family:var(--mono);font-size:0.78rem;color:#f87171;">'
            f'{len(alerts)} active stock alert(s) require attention.</div>',
            unsafe_allow_html=True,
        )

        for _, row in alerts.iterrows():
            shortage = max(float(row["reorder_quantity"]) - float(row["qty"]), 0)
            alert_card(
                title=row["ingredient"],
                subtitle=f"{row['branch']} · Reorder qty: {row['reorder_quantity']} {row['unit']}",
                detail=f"On hand: {row['qty']} {row['unit']}  ·  Short by: {shortage:.1f} {row['unit']}",
            )

        st.markdown("<br>", unsafe_allow_html=True)
        if role in ("admin","manager"):
            section_header("Resolve Alert")
            ra, rb = st.columns([1,1])
            with ra:
                inv_id = st.number_input("Inventory ID", min_value=1, step=1)
            with rb:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Mark Resolved", type="primary"):
                    ok = db.execute(
                        """UPDATE Inventory SET alert_resolved=1,
                           alert_resolved_at=NOW() WHERE inventory_id=:id""",
                        {"id": int(inv_id)},
                    )
                    if ok:
                        st.success("Alert resolved.")
                        st.rerun()
                    else:
                        st.error("Failed to resolve.")


with tab2:
    f1, f2 = st.columns(2)
    with f1:
        branches = db.query(
            "SELECT branch_id, name FROM Branch WHERE (:branch_id IS NULL OR branch_id = :branch_id) ORDER BY name",
            {"branch_id": scope_branch_id if not is_admin else None},
        )
        bmap = {"All": None}
        if not branches.empty:
            bmap.update(dict(zip(branches["name"], branches["branch_id"])))
        sel_b = st.selectbox("Branch", list(bmap.keys()))
    with f2:
        show_low = st.checkbox("Show below reorder level only", value=False)

    where_clauses = ["1=1"]
    params = {}
    if not is_admin and scope_branch_id:
        where_clauses.append("inv.branch_id = :scope_branch_id")
        params["scope_branch_id"] = scope_branch_id
    if bmap[sel_b] is not None:
        where_clauses.append("inv.branch_id = :branch_id")
        params["branch_id"] = int(bmap[sel_b])
    if show_low:
        where_clauses.append("inv.quantity_on_hand <= inv.reorder_level")

    stock = db.query(f"""
        SELECT br.name AS branch, i.name AS ingredient, i.unit,
               inv.quantity_on_hand AS qty,
               inv.reorder_level, inv.reorder_quantity,
               inv.alert_triggered,
               inv.updated_at
        FROM Inventory inv
        JOIN Branch br    ON inv.branch_id=br.branch_id
        JOIN Ingredient i ON inv.ingredient_id=i.ingredient_id
        WHERE {db.build_where_clause(where_clauses)}
        ORDER BY br.name, i.name
    """, params)

    if stock.empty and bmap.get(sel_b):
        initialized = db.initialize_branch_inventory(int(bmap[sel_b]))
        if initialized > 0:
            stock = db.query(f"""
                SELECT br.name AS branch, i.name AS ingredient, i.unit,
                       inv.quantity_on_hand AS qty,
                       inv.reorder_level, inv.reorder_quantity,
                       inv.alert_triggered,
                       inv.updated_at
                FROM Inventory inv
                JOIN Branch br    ON inv.branch_id=br.branch_id
                JOIN Ingredient i ON inv.ingredient_id=i.ingredient_id
                WHERE {db.build_where_clause(where_clauses)}
                ORDER BY br.name, i.name
            """, params)

    if stock.empty:
        if bmap.get(sel_b):
            st.info("No inventory records found for this branch yet. This usually means the branch has no recipe or inventory template configured.")
        else:
            st.info("No inventory records found.")
    else:
        m1,m2,m3 = st.columns(3)
        m1.metric("Ingredients Tracked", f"{len(stock):,}")
        m2.metric("Alerts Active",       f"{stock['alert_triggered'].sum():,}")
        m3.metric("Below Reorder Level", f"{(stock['qty'] <= stock['reorder_level']).sum():,}")
        st.markdown("<br>", unsafe_allow_html=True)

        display = stock.copy()
        
        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True,
            column_order=["branch", "ingredient", "unit", "qty", "reorder_level", "reorder_quantity", "alert_triggered", "updated_at"],
            column_config={
                "branch": "Branch",
                "ingredient": "Ingredient",
                "unit": "Unit",
                "qty": "On Hand",
                "reorder_level": "Reorder Level",
                "reorder_quantity": "Reorder Qty",
                "alert_triggered": st.column_config.CheckboxColumn("Alert"),
                "updated_at": st.column_config.DatetimeColumn("Updated", format="D MMM, h:mm a")
            }
        )

        col_v, _ = st.columns([1.2, 1])
        with col_v:
            st.plotly_chart(
                charts.bar(
                    stock.groupby("branch")["alert_triggered"].sum().reset_index()
                        .rename(columns={"alert_triggered":"alerts"}),
                    x="branch", y="alerts",
                    title="Active Alerts by Branch",
                    color="#EF4444"
                ),
                use_container_width=True,
            )


with tab3:
    st.markdown("### Purchase Order Suggestions")
    st.markdown("Automated suggestions based on ingredients currently below their reorder level.")
    
    suggestions = db.query("""
        SELECT br.name AS branch, i.name AS ingredient, i.unit,
               inv.quantity_on_hand AS qty, inv.reorder_level,
               inv.reorder_quantity AS suggested_qty,
               inv.branch_id, inv.ingredient_id
        FROM Inventory inv
        JOIN Branch br    ON inv.branch_id=br.branch_id
        JOIN Ingredient i ON inv.ingredient_id=i.ingredient_id
        WHERE inv.quantity_on_hand <= inv.reorder_level
        AND inv.reorder_quantity > 0
        AND (:branch_id IS NULL OR inv.branch_id = :branch_id)
        ORDER BY br.name, i.name
    """, {"branch_id": scope_branch_id if not is_admin else None})

    if suggestions.empty:
        st.success("No suggestions! All stock levels are currently above reorder levels.")
    else:
        st.dataframe(
            suggestions.rename(columns={
                "branch":"Branch", "ingredient":"Ingredient", "unit":"Unit",
                "qty":"Current Stock", "reorder_level":"Reorder Level",
                "suggested_qty":"Suggested PO Qty"
            })[["Branch", "Ingredient", "Unit", "Current Stock", "Reorder Level", "Suggested PO Qty"]],
            use_container_width=True,
            hide_index=True
        )
        
        st.info("You can use these suggestions when creating a new Purchase Order in the next tab.")


with tab4:
    po_sub1, po_sub2 = st.tabs(["View Orders", "Create Purchase"])
    
    with po_sub1:
        pos = db.query("""
            SELECT po.po_id, br.name AS branch, s.name AS supplier,
                   po.status, po.total_cost, po.ordered_at, po.received_at, po.notes
            FROM Purchase_Order po
            JOIN Branch br  ON po.branch_id=br.branch_id
            JOIN Supplier s ON po.supplier_id=s.supplier_id
            WHERE (:branch_id IS NULL OR po.branch_id = :branch_id)
            ORDER BY po.ordered_at DESC
        """, {"branch_id": scope_branch_id if not is_admin else None})

        if pos.empty:
            st.info("No purchase orders found.")
        else:
            po_delay = int(AUTOMATION.get("PO_AUTO_RECEIVE_MINUTES", 2))
            refresh_s = max(1, int(REFRESH.get("INVENTORY_MS", 45000) // 1000))
            st.caption(
                f"**Sent** orders auto-receive after **{po_delay} minute(s)** (inventory updates then; status becomes **received**). "
                f"This page auto-refreshes about every **{refresh_s}s**."
            )
            display = pos.copy()
            etas = []
            for _, row in display.iterrows():
                stt = str(row["status"]).lower()
                if stt != "sent" or pd.notna(row.get("received_at")):
                    etas.append("—")
                    continue
                ordered = pd.to_datetime(row["ordered_at"], errors="coerce")
                if pd.isna(ordered):
                    etas.append("—")
                    continue
                mins_since = (pd.Timestamp.now() - ordered).total_seconds() / 60.0
                if mins_since < 0:
                    etas.append(f"Starts in ~{int(round(abs(mins_since)))} min")
                    continue
                remain = max(0.0, po_delay - mins_since)
                etas.append(f"~{int(round(remain))} min" if remain > 0.5 else "Receiving soon…")
            display["stock_update_in"] = etas

            st.dataframe(
                display,
                use_container_width=True,
                hide_index=True,
                column_order=[
                    "po_id",
                    "branch",
                    "supplier",
                    "status",
                    "stock_update_in",
                    "total_cost",
                    "ordered_at",
                    "received_at",
                    "notes",
                ],
                column_config={
                    "po_id": st.column_config.NumberColumn("PO#", format="%d"),
                    "branch": "Branch",
                    "supplier": "Supplier",
                    "status": st.column_config.TextColumn("Status"),
                    "stock_update_in": "Stock update",
                    "total_cost": st.column_config.NumberColumn("Total", format="PKR %d"),
                    "ordered_at": st.column_config.DatetimeColumn("Ordered", format="D MMM YYYY, h:mm a"),
                    "received_at": st.column_config.DatetimeColumn("Received", format="D MMM YYYY, h:mm a"),
                    "notes": "Notes",
                },
            )
    
    with po_sub2:
        if role not in ("admin", "manager"):
            st.warning("Only admins and managers can create purchase orders.")
        else:
            section_header("Create New Purchase Order")
            
            
            branches = db.query(
                """
                SELECT branch_id, name
                FROM Branch
                WHERE status='open'
                  AND (:branch_id IS NULL OR branch_id = :branch_id)
                ORDER BY name
                """,
                {"branch_id": scope_branch_id if not is_admin else None},
            )
            if branches.empty:
                st.error("No branches available.")
            else:
                branch_map = dict(zip(branches["name"], branches["branch_id"]))
                selected_branch_name = st.selectbox("Select Branch", list(branch_map.keys()))
                selected_branch_id = branch_map[selected_branch_name]
                
                
                suppliers = db.query("SELECT supplier_id, name FROM Supplier WHERE is_active=1 ORDER BY name")
                if suppliers.empty:
                    st.error("No suppliers available.")
                else:
                    supplier_map = dict(zip(suppliers["name"], suppliers["supplier_id"]))
                    selected_supplier_name = st.selectbox("Select Supplier", list(supplier_map.keys()))
                    selected_supplier_id = supplier_map[selected_supplier_name]

                    if st.session_state.get("po_supplier_id") != selected_supplier_id:
                        st.session_state["po_supplier_id"] = selected_supplier_id
                        st.session_state["po_items"] = {}
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.subheader("Add Ingredients to Order")
                    
                    
                    supplier_ingredients = db.get_supplier_catalog(selected_supplier_id)
                    
                    if "po_items"not in st.session_state:
                        st.session_state["po_items"] = {}
                    
                    if not supplier_ingredients.empty:
                        st.caption(f"{selected_supplier_name} has {len(supplier_ingredients)} supplier-priced item(s). Quantity will auto-calculate from the saved supplier price.")
                        add_col1, add_col2, add_col3 = st.columns([2, 1, 1])
                        with add_col1:
                            ing_options = {f"{row['name']} ({row['unit']})": row['ingredient_id'] 
                                          for _, row in supplier_ingredients.iterrows()}
                            selected_ing_display = st.selectbox("Ingredient", list(ing_options.keys()), key="po_ing_select")
                            selected_ing_id = ing_options[selected_ing_display]
                            
                            
                            ing_row = supplier_ingredients[supplier_ingredients['ingredient_id'] == selected_ing_id].iloc[0]
                            supplier_unit_cost = float(ing_row['unit_cost']) if pd.notna(ing_row['unit_cost']) else 0
                            ing_unit = ing_row['unit']
                        
                        with add_col2:
                            qty = st.number_input("Quantity", min_value=0.1, step=0.1, value=1.0, key="po_qty")
                        
                        with add_col3:
                            price_display_key = f"po_cost_{selected_supplier_id}_{selected_ing_id}"
                            unit_cost_input = st.number_input(
                                "Unit Cost (PKR)", 
                                min_value=0.0, 
                                step=1.0, 
                                value=supplier_unit_cost,
                                key=price_display_key,
                                disabled=True,
                                help="This price comes from the supplier pricing list."
                            )
                        st.caption(f"Line total: PKR {(qty * unit_cost_input):,.0f}")
                        
                        if st.button("Add Item", key="po_add_btn"):
                            ing_name = ing_row['name']
                            if unit_cost_input <= 0:
                                st.error("Set a valid supplier price first in Supplier Pricing.")
                            elif selected_ing_id not in st.session_state["po_items"]:
                                st.session_state["po_items"][selected_ing_id] = {
                                    "name": ing_name,
                                    "unit": ing_unit,
                                    "quantity": qty,
                                    "unit_cost": unit_cost_input
                                }
                                st.success(f"Added {ing_name} to order")
                                st.rerun()
                            else:
                                st.warning(f"{ing_name} is already in the order")
                    else:
                        st.info("No priced items found for this supplier yet. Add the supplier's items and prices in Supplier Pricing first.")
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.subheader("Order Summary")
                    
                    if st.session_state["po_items"]:
                        total_cost = 0
                        cols = st.columns([2, 1, 1, 1])
                        with cols[0]:
                            st.write("**Ingredient**")
                        with cols[1]:
                            st.write("**Qty**")
                        with cols[2]:
                            st.write("**Cost/Unit**")
                        with cols[3]:
                            st.write("**Subtotal**")
                        
                        for ing_id, item in st.session_state["po_items"].items():
                            cols = st.columns([2, 1, 1, 1])
                            subtotal = item["quantity"] * item["unit_cost"]
                            total_cost += subtotal
                            with cols[0]:
                                st.write(item["name"])
                            with cols[1]:
                                st.write(f"{item['quantity']} {item['unit']}")
                            with cols[2]:
                                st.write(f"PKR {item['unit_cost']:.0f}")
                            with cols[3]:
                                st.write(f"PKR {subtotal:.0f}")
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.markdown(f"**Total Order Value: PKR {total_cost:,.0f}**")
                        
                        notes = st.text_area("Order Notes (Optional)", placeholder="Any special instructions...")
                        
                        col_submit, col_clear = st.columns(2)
                        with col_submit:
                            if st.button("Place Purchase Order", type="primary", use_container_width=True):
                                
                                po_id = db.execute_get_id("""
                                    INSERT INTO Purchase_Order (branch_id, supplier_id, status, total_cost, notes)
                                    VALUES (:b, :s, 'sent', :tc, :n)
                                """, {
                                    "b": int(selected_branch_id),
                                    "s": int(selected_supplier_id),
                                    "tc": float(total_cost),
                                    "n": (notes or "").strip(),
                                })
                                
                                if po_id:
                                    
                                    for ing_id, item in st.session_state["po_items"].items():
                                        db.execute("""
                                            INSERT INTO Purchase_Order_Item (po_id, ingredient_id, quantity_ordered, unit_cost)
                                            VALUES (:po, :ing, :qty, :cost)
                                        """, {
                                            "po": int(po_id),
                                            "ing": int(ing_id),
                                            "qty": float(item["quantity"]),
                                            "cost": float(item["unit_cost"]),
                                        })
                                    db.record_purchase_order_expense(
                                        int(po_id), int(selected_branch_id), float(total_cost)
                                    )
                                    actor = int(auth_user_id) if auth_user_id is not None else 0
                                    db.log_audit_event(
                                        actor,
                                        "purchase_order_placed",
                                        "Purchase_Order",
                                        int(po_id),
                                        {
                                            "branch_id": int(selected_branch_id),
                                            "total_cost": float(total_cost),
                                        },
                                    )
                                    st.session_state["po_items"] = {}
                                    delay = int(AUTOMATION.get("PO_AUTO_RECEIVE_MINUTES", 2))
                                    st.success(
                                        f"Purchase order **#{po_id}** placed. "
                                        f"**PKR {total_cost:,.0f}** is booked as a **PO expense** (net revenue reflects it). "
                                        f"Inventory updates automatically after **{delay} minute(s)**; status will show **received**."
                                    )
                                    st.rerun()
                                else:
                                    st.error("Failed to create purchase order.")
                        
                        with col_clear:
                            if st.button("Clear Items", use_container_width=True):
                                st.session_state["po_items"] = {}
                                st.rerun()
                    else:
                        st.info("Add items to create an order")


with tab5:
    tab4a, tab4b = st.tabs(["Transactions", "Supplier Pricing"])
    
    with tab4a:
        txns = db.query("""
            SELECT st.txn_id, br.name AS branch, i.name AS ingredient,
                   st.txn_type, st.quantity, i.unit, st.note, st.created_at
            FROM Stock_Transaction st
            JOIN Inventory inv ON st.inventory_id=inv.inventory_id
            JOIN Branch br     ON inv.branch_id=br.branch_id
            JOIN Ingredient i  ON inv.ingredient_id=i.ingredient_id
            WHERE (:branch_id IS NULL OR inv.branch_id = :branch_id)
            ORDER BY st.created_at DESC LIMIT 100
        """, {"branch_id": scope_branch_id if not is_admin else None})

        if txns.empty:
            st.info("No transactions found.")
        else:
            display = txns.copy()
            display["created_at"] = pd.to_datetime(display["created_at"])
            
            st.dataframe(
                display,
                use_container_width=True,
                hide_index=True,
                column_order=["txn_id", "branch", "ingredient", "txn_type", "quantity", "unit", "note", "created_at"],
                column_config={
                    "txn_id": st.column_config.NumberColumn("#", format="%d"),
                    "branch": "Branch",
                    "ingredient": "Ingredient",
                    "txn_type": "Type",
                    "quantity": "Qty",
                    "unit": "Unit",
                    "note": "Note",
                    "created_at": st.column_config.DatetimeColumn("Time", format="D MMM YYYY, h:mm a")
                }
            )
    
    with tab4b:
        if role != "admin":
            st.warning("Only admins can manage supplier pricing.")
        else:
            section_header("Manage Supplier Pricing")
            
            suppliers = db.query("SELECT supplier_id, name FROM Supplier WHERE is_active=1 ORDER BY name")
            if suppliers.empty:
                st.error("No suppliers available.")
            else:
                supplier_map = dict(zip(suppliers["name"], suppliers["supplier_id"]))
                selected_supplier_name = st.selectbox("Select Supplier to Edit", list(supplier_map.keys()), key="sp_supplier_select")
                selected_supplier_id = supplier_map[selected_supplier_name]
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                
                current_prices = db.get_supplier_catalog(selected_supplier_id)
                candidate_ingredients = db.get_supplier_candidate_ingredients(selected_supplier_id)
                ingredient_labels = {
                    int(row["ingredient_id"]): f"{row['name']} ({row['unit']})"
                    for _, row in candidate_ingredients.iterrows()
                } if not candidate_ingredients.empty else {}
                existing_ids = [int(row["ingredient_id"]) for _, row in current_prices.iterrows()] if not current_prices.empty else []
                suggested_ids = [int(row["ingredient_id"]) for _, row in candidate_ingredients.iterrows()] if not candidate_ingredients.empty else []
                selected_ids = st.multiselect(
                    "Ingredients this supplier provides",
                    options=list(ingredient_labels.keys()),
                    default=existing_ids if existing_ids else suggested_ids,
                    format_func=lambda ing_id: ingredient_labels.get(ing_id, str(ing_id)),
                    key=f"supplier_catalog_{selected_supplier_id}",
                    help="Pick only the items this supplier actually sells. Purchase orders will only use these supplier-priced items.",
                )
                st.caption("Purchase orders use these saved supplier prices automatically.")
                
                if not selected_ids:
                    st.info("No items assigned to this supplier yet.")
                else:
                    price_lookup = {}
                    if not current_prices.empty:
                        for _, row in current_prices.iterrows():
                            price_lookup[int(row["ingredient_id"])] = {
                                "name": row["name"],
                                "unit": row["unit"],
                                "default_unit_cost": float(row["unit_cost"]) if pd.notna(row["unit_cost"]) else 0.0,
                            }
                    if not candidate_ingredients.empty:
                        for _, row in candidate_ingredients.iterrows():
                            ing_id = int(row["ingredient_id"])
                            if ing_id not in price_lookup:
                                price_lookup[ing_id] = {
                                    "name": row["name"],
                                    "unit": row["unit"],
                                    "default_unit_cost": 0.0,
                                }

                    st.markdown("**Update Prices**")
                    
                    price_updates = {}
                    cols = st.columns([2, 1, 1])
                    with cols[0]:
                        st.write("**Ingredient**")
                    with cols[1]:
                        st.write("**Unit**")
                    with cols[2]:
                        st.write("**Unit Cost (PKR)**")
                    
                    for ing_id in selected_ids:
                        item = price_lookup[ing_id]
                        cols = st.columns([2, 1, 1])
                        current_cost = item["default_unit_cost"]
                        
                        with cols[0]:
                            st.write(item["name"])
                        with cols[1]:
                            st.write(item["unit"])
                        with cols[2]:
                            new_cost = st.number_input(
                                f"Cost for {item['name']}", 
                                min_value=0.0, 
                                step=1.0, 
                                value=current_cost,
                                key=f"sp_cost_{selected_supplier_id}_{ing_id}",
                                label_visibility="collapsed"
                            )
                            price_updates[ing_id] = new_cost
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Save All Prices", type="primary", use_container_width=True):
                        missing_prices = [
                            price_lookup[ing_id]["name"]
                            for ing_id, new_cost in price_updates.items()
                            if new_cost <= 0
                        ]
                        if missing_prices:
                            st.error(f"Enter a supplier price above 0 for: {', '.join(missing_prices)}")
                        else:
                            existing_price_rows = db.query(
                                "SELECT ingredient_id FROM Supplier_Price WHERE supplier_id = :supplier_id",
                                {"supplier_id": selected_supplier_id},
                            )
                            existing_price_ids = {
                                int(row["ingredient_id"]) for _, row in existing_price_rows.iterrows()
                            } if not existing_price_rows.empty else set()
                            selected_id_set = set(selected_ids)

                            for ing_id in existing_price_ids - selected_id_set:
                                db.execute(
                                    """
                                    DELETE FROM Supplier_Price
                                    WHERE supplier_id = :supplier_id AND ingredient_id = :ingredient_id
                                    """,
                                    {"supplier_id": selected_supplier_id, "ingredient_id": ing_id},
                                )

                            for ing_id, new_cost in price_updates.items():
                                
                                db.execute("""
                                    INSERT INTO Supplier_Price (supplier_id, ingredient_id, unit_cost, updated_at)
                                    VALUES (:supplier_id, :ingredient_id, :unit_cost, NOW())
                                    ON DUPLICATE KEY UPDATE 
                                        unit_cost = VALUES(unit_cost),
                                        updated_at = NOW()
                                """, {
                                    "supplier_id": selected_supplier_id,
                                    "ingredient_id": ing_id,
                                    "unit_cost": new_cost
                                })
                            db.get_supplier_catalog.clear()
                            db.get_supplier_candidate_ingredients.clear()
                            st.success("Supplier prices updated successfully!")
                            st.rerun()
