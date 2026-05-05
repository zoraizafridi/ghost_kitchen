import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Ghost Kitchen",
    layout="wide",
    page_icon="restaurant",
    initial_sidebar_state="expanded",
)

import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))

from styles import inject_css, sidebar_logo, sidebar_nav_label, sidebar_user_panel
from auth_manager import require_auth, logout as auth_logout
from streamlit_autorefresh import st_autorefresh
from config import REFRESH

inject_css()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


CUSTOMER_SESSION_KEYS = [
    "portal",
    "cust_step",
    "cust_branch",
    "cust_branch_id",
    "cust_branch_name",
    "cust_cart",
    "cust_name",
    "cust_phone",
    "cust_order_id",
    "cust_customer_id",
    "landing_mode",
]

STAFF_SESSION_KEYS = [
    "portal",
    "current_page",
    "landing_mode",
    "auth_logged_in",
    "auth_name",
    "auth_role",
    "auth_branch_id",
    "auth_city",
    "auth_user_id",
    "login_time",
    "_login_attempt_times",
    "last_notif_count",
]


def _clear_session(keys):
    for key in keys:
        st.session_state.pop(key, None)


def _exec_page_script(relative_path, page_globals=None, strip_page_config=False):
    base_path = Path(BASE_DIR).resolve()
    full_path = (base_path / relative_path).resolve()
    pages_root = (base_path / "pages").resolve()

    # Ensure dynamic script execution stays inside the project pages directory.
    if pages_root not in full_path.parents:
        raise ValueError(f"Unsafe page path blocked: {relative_path}")

    with open(full_path, "r", encoding="utf-8") as file:
        code = file.read()
    if strip_page_config:
        code = re.sub(
            r"st\.set_page_config\([\s\S]*?\)",
            "# set_page_config removed",
            code,
            flags=re.DOTALL,
        )
    globals_dict = {"__name__": "__main__", "__file__": str(full_path)}
    if page_globals:
        globals_dict.update(page_globals)
    exec(compile(code, str(full_path), "exec"), globals_dict)




def _show_landing():
    st.markdown(
        "<style>#MainMenu,footer,header{visibility:hidden;}"
        "section[data-testid='stSidebar']{display:none!important;}</style>",
        unsafe_allow_html=True,
    )

    
    st.markdown(
        """
        <div style="text-align:center;padding:8vh 0 4vh 0;">
          <div style="display:inline-block;position:relative;">
            <div style="font-family:var(--serif);font-size:4.5rem;
                        font-weight:700;letter-spacing:0.25em;
                        line-height:1.1;
                        color: #F5B7A1;">
              GHOST KITCHEN
            </div>
            <div style="font-size:0.8rem;text-transform:uppercase;letter-spacing:0.5em;
                        color:#A0A0A0;margin-top:12px;font-family:var(--sans);font-weight:600;">
              Karachi · Lahore · Islamabad · Rawalpindi
            </div>
            <div style="width:100px;height:3px;background:#F5B7A1;
                        margin:24px auto 0 auto;border-radius:2px;"></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    
    col_l, col_c1, col_c2, col_r = st.columns([1, 1.4, 1.4, 1])

    with col_c1:
        st.markdown(
            """
            <div style="background:#1A1A1A;border:none;border-radius:8px;
                        padding:2.4rem 1.8rem;text-align:center;
                        height:230px;display:flex;flex-direction:column;
                        align-items:center;justify-content:center;overflow:hidden;
                        box-shadow:0 6px 16px rgba(0, 0, 0, 0.3);">
              <div style="font-family:var(--serif);font-size:1.5rem;
                          font-weight:700;color:#F5B7A1;margin-bottom:0.8rem;letter-spacing:0.15em;text-transform:uppercase;">
                Order Food
              </div>
              <div style="font-size:0.95rem;color:#EAEAEA;line-height:1.7;
                          font-family:var(--sans);opacity:0.95;">
                Browse menus and place orders<br>as a guest. No sign-up needed.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        if st.button("Order Food Now", key="btn_order_menu", use_container_width=True, type="primary"):
            st.session_state["landing_mode"] = "order_menu"
            st.rerun()

    with col_c2:
        st.markdown(
            """
            <div style="background:#1A1A1A;border:none;border-radius:10px;
                        padding:2.4rem 1.8rem;text-align:center;
                        height:230px;display:flex;flex-direction:column;
                        align-items:center;justify-content:center;overflow:hidden;
                        box-shadow:0 8px 32px rgba(0,0,0,0.5);">
              <div style="font-family:var(--serif);font-size:1.5rem;
                          font-weight:700;color:#F5B7A1;margin-bottom:0.8rem;letter-spacing:0.15em;text-transform:uppercase;">
                Staff Portal
              </div>
              <div style="font-size:0.95rem;color:#EAEAEA;line-height:1.7;
                          font-family:var(--sans);opacity:0.95;">
                Internal management system<br>for kitchen and operations staff.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Staff Login", key="btn_staff", use_container_width=True, type="primary"):
            st.session_state["portal"] = "staff"
            st.session_state.pop("landing_mode", None)
            st.rerun()



    
    if st.session_state.get("landing_mode") == "order_menu":
        st.markdown("<br>", unsafe_allow_html=True)
        _, menu_col, _ = st.columns([1, 2.8, 1])
        with menu_col:
            st.markdown(
                """
                <div style="background:#1A1A1A;border:none;border-radius:8px;
                            padding:2rem 1.8rem;text-align:center;
                            font-family:'Times New Roman', serif;
                            box-shadow:0 6px 16px rgba(0, 0, 0, 0.3);">
                  <div style="font-size:1.6rem;font-weight:700;color:#F5B7A1;
                              margin-bottom:1.5rem;letter-spacing:0.15em;font-family:var(--serif);text-transform:uppercase;">
                    Choose a Location
                  </div>
                  <div style="font-size:0.95rem;color:#EAEAEA;margin-bottom:1.5rem;
                              font-family:var(--sans);opacity:0.8;line-height:1.6;">
                    Select your nearest branch to view the current menu and delivery availability.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            m1, m2 = st.columns(2)
            with m1:
                if st.button("Place Order", key="menu_place_order", 
                           use_container_width=True, type="primary"):
                    st.session_state["portal"] = "customer"
                    st.session_state.pop("landing_mode", None)
                    st.rerun()
            with m2:
                if st.button("Track Order", key="menu_track_order", use_container_width=True):
                    st.session_state["landing_mode"] = "track"
                    st.rerun()
            
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Back", key="menu_back", use_container_width=True):
                st.session_state.pop("landing_mode", None)
                st.rerun()
        st.stop()

    
    if st.session_state.get("landing_mode") == "track":
        st.markdown("<br>", unsafe_allow_html=True)
        _, form_col, _ = st.columns([1, 2.8, 1])
        with form_col:
            st.markdown(
                """
                <div style="background:#1A1A1A;border:none;border-radius:10px;
                            padding:1.5rem 1.8rem;box-shadow:0 8px 32px rgba(0,0,0,0.5);
                            font-family:'Times New Roman', serif;text-align:center;">
                  <div style="font-size:0.8rem;text-transform:uppercase;letter-spacing:0.2em;
                              color:#F5B7A1;margin-bottom:0.5rem;font-weight:700;">Track Your Order</div>
                  <div style="font-size:0.75rem;color:#A0A0A0;">
                    Enter your Order ID to monitor preparation progress.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            track_order_id = st.number_input(
                "Order ID", min_value=1, step=1, value=1, key="landing_track_id"
            )
            track_clicked = st.button(
                "Find My Order", key="landing_track_btn",
                use_container_width=True, type="primary"
            )
            
            back_clicked = st.button(
                "Back to Menu", key="track_form_back",
                use_container_width=True
            )
            if back_clicked:
                st.session_state["landing_mode"] = "order_menu"
                st.rerun()

        
        if track_clicked:
            import database as _db
            import pandas as _pd
            _db.sync_order_automation()
            result = _db.query(
                """
                SELECT o.order_id, o.customer_id, o.status, o.total_amount, o.placed_at, o.updated_at, o.notes,
                       br.name AS branch, bd.name AS brand
                FROM `Order` o
                JOIN Branch br  ON o.branch_id   = br.branch_id
                JOIN Brand bd   ON br.brand_id    = bd.brand_id
                WHERE o.order_id = :oid
                LIMIT 1
                """,
                {"oid": int(track_order_id)}
            )
            _, res_col, _ = st.columns([1, 2.8, 1])
            with res_col:
                if result.empty:
                    st.error("No order found. Please check your Order ID.")
                else:
                    r = result.iloc[0]
                    STATUS_STEPS = {
                        "pending": 1, "confirmed": 2, "preparing": 3,
                        "ready": 4, "out_for_delivery": 5, "delivered": 6,
                    }
                    step_n = STATUS_STEPS.get(str(r["status"]), 0)
                    placed = _pd.to_datetime(r["placed_at"]).strftime("%d %b %Y %H:%M")

                    
                    steps_info = [
                        ("pending",          "Placed"),
                        ("confirmed",        "Confirmed"),
                        ("preparing",        "Preparing"),
                        ("ready",            "Ready"),
                        ("out_for_delivery", "On Way"),
                        ("delivered",        "Delivered"),
                    ]
                    prog_html = '<div style="display:flex;align-items:center;margin:1.2rem 0 0.8rem 0;">'
                    for i, (s_key, s_label) in enumerate(steps_info, 1):
                        done   = i < step_n
                        active = i == step_n
                        c_     = "#F5B7A1"if (active or done) else "#333"
                        text_c = "#EAEAEA"if (active or done) else "#666"
                        prog_html += (
                            f'<div style="display:flex;flex-direction:column;align-items:center;flex:1;">'
                            f'<div style="width:24px;height:24px;border-radius:50%;background:{c_};display:flex;align-items:center;justify-content:center;font-size:0.7rem;font-weight:700;color:{"#000"if done or active else "#999"};">{""if done else str(i)}</div>'
                            f'<div style="font-size:0.6rem;color:{text_c};margin-top:5px;font-family:Times New Roman, serif;text-align:center;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;">{s_label}</div>'
                            f'</div>'
                        )
                        if i < len(steps_info):
                            lc = "#F5B7A1"if done else "#333"
                            prog_html += f'<div style="flex:0 0 20px;height:2px;background:{lc};margin-bottom:18px;"></div>'
                    prog_html += '</div>'

                    if str(r["status"]) == "cancelled":
                        prog_html = '<div style="background:#FEF2F2;border:1px solid #DC2626;border-radius:4px;padding:0.7rem 1rem;text-align:center;font-family:Times New Roman, serif;color:#DC2626;font-weight:700;margin:0.8rem 0;">This order has been cancelled.</div>'

                    
                    import json
                    import re

                    def _get_meta(notes):
                        if not notes or "[[AUTO_META]]"not in notes: return {}
                        m = re.search(r"\[\[AUTO_META\]\](\{.*\})", notes)
                        return json.loads(m.group(1)) if m else {}

                    def _parse_iso(val):
                        return _pd.to_datetime(val) if val else None

                    # Calculate countdown timer based on status and timestamps
                    def _get_max_prep(oid):
                        p = _db.query("SELECT MAX(mi.prep_time_min) as m FROM Order_Item oi JOIN Menu_Item mi ON oi.item_id=mi.item_id WHERE oi.order_id=:oid", {"oid": oid})
                        return int(p.iloc[0]["m"]) if not p.empty and p.iloc[0]["m"] else 15
                    
                    def _is_fifo(oid):
                        d = _db.query("SELECT delivery_id FROM Delivery WHERE order_id=:oid", {"oid": oid})
                        return not d.empty
                    
                    now_ts = _pd.Timestamp.now()
                    status = str(r["status"])
                    placed_at = r["placed_at"]
                    updated_at = r["updated_at"]
                    oid = int(r["order_id"])
                    
                    timer_html = ""
                    eta_html = ""
                    eta_time = None
                    
                    # Default messages
                    default_msgs = {
                        "pending": "Awaiting confirmation...",
                        "confirmed": "Starting preparation...",
                        "preparing": "Preparing your order...",
                        "ready": "Ready for dispatch",
                        "out_for_delivery": "Out for delivery",
                    }
                    timer_text = default_msgs.get(status, "")
                    
                    if status == "pending" and placed_at:
                        secs = (now_ts - _pd.to_datetime(placed_at)).total_seconds()
                        left = max(0, 30 - secs)
                        timer_text = f'{int(left)}s to confirmation' if left > 0 else 'Awaiting confirmation...'
                        eta_time = now_ts + _pd.Timedelta(minutes=(left/60) + 2 + 15 + 20)
                    elif status == "confirmed" and updated_at:
                        secs = (now_ts - _pd.to_datetime(updated_at)).total_seconds()
                        left = max(0, 120 - secs)
                        timer_text = f'{int(left)}s until prep starts' if left > 0 else 'Starting preparation...'
                        eta_time = now_ts + _pd.Timedelta(minutes=(left/60) + 15 + 20)
                    elif status == "preparing" and updated_at:
                        max_prep = _get_max_prep(oid)
                        mins = (now_ts - _pd.to_datetime(updated_at)).total_seconds() / 60
                        left = max(0, max_prep - int(mins))
                        is_fifo = _is_fifo(oid)
                        dispatch = 30 if is_fifo else 20
                        timer_text = f'{left}m prep time remaining' if left > 0 else 'Finalizing preparation...'
                        eta_time = now_ts + _pd.Timedelta(minutes=left + dispatch + 20)
                    elif status == "ready" and updated_at:
                        is_fifo = _is_fifo(oid)
                        wait = 30 if is_fifo else 20
                        mins = (now_ts - _pd.to_datetime(updated_at)).total_seconds() / 60
                        left = max(0, wait - int(mins))
                        timer_text = f'{left}m until dispatch' if left > 0 else 'Courier arriving...'
                        eta_time = now_ts + _pd.Timedelta(minutes=left + 20)
                    elif status == "out_for_delivery" and updated_at:
                        mins = (now_ts - _pd.to_datetime(updated_at)).total_seconds() / 60
                        left = max(0, 20 - int(mins))
                        timer_text = f'{left}m delivery time remaining' if left > 0 else 'Arriving any moment!'
                        eta_time = now_ts + _pd.Timedelta(minutes=left)
                    elif status == "delivered":
                        timer_text = 'Order delivered!'
                    
                    if status in ("pending", "confirmed", "preparing", "ready", "out_for_delivery"):
                        timer_html = f'<div style="text-align:center;margin:1rem 0;"><div style="display:inline-block;background:linear-gradient(135deg,#F5B7A1 0%,#E8A990 100%);color:#000;padding:12px 24px;border-radius:10px;font-weight:700;font-family:var(--serif);font-size:1rem;letter-spacing:0.05em;box-shadow:0 8px 24px rgba(245,183,161,0.4);">{timer_text}</div></div>'
                    
                    if eta_time:
                        eta_html = f'<div style="color:#A0A0A0;margin-top:8px;">Est. Delivery: <b style="color:#F5B7A1">{eta_time.strftime("%H:%M")}</b></div>'

                    st.markdown(
                        f"""
<div style="background:#1A1A1A;border:none;border-radius:10px;padding:2rem;font-family:var(--serif);box-shadow:0 12px 40px rgba(0,0,0,0.6);margin-top:1.5rem;">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem;">
<div style="font-size:1.5rem;font-weight:700;color:#F5B7A1;letter-spacing:0.05em;">Order #{r['order_id']}</div>
<span style="display:inline-block;padding:6px 14px;border-radius:4px;background:#F5B7A1;color:#000;font-size:0.75rem;font-weight:800;text-transform:uppercase;letter-spacing:0.1em;">{str(r['status']).replace('_','')}</span>
</div>
{prog_html}
{timer_html}
<div style="border-top:1px solid rgba(255,255,255,0.05);margin-top:1.5rem;padding-top:1.2rem;font-size:0.85rem;color:#A0A0A0;font-family:var(--sans);">
<div style="margin-bottom:8px;">Brand: <b style="color:#EAEAEA">{r['brand']} — {r['branch']}</b></div>
<div style="margin-bottom:8px;">Placed: <b style="color:#EAEAEA">{placed}</b></div>
{eta_html}
<div style="margin-top:16px;border-top:1px solid rgba(245, 183, 161, 0.1);padding-top:12px;">
<span style="font-size:0.8rem;text-transform:uppercase;letter-spacing:0.1em;color:#A0A0A0;display:block;margin-bottom:4px;">Amount Paid</span>
<span style="color:#F5B7A1;font-size:1.8rem;font-weight:800;font-family:var(--serif);">PKR {float(r['total_amount']):,.0f}</span>
</div>
</div>
</div>
""",
                        unsafe_allow_html=True,
                    )
                    st.markdown("<br>", unsafe_allow_html=True)
                    c1, c2 = st.columns(2)
                    with c1:
                        if st.button("Place Another Order", key="landing_order_again", use_container_width=True, type="primary"):
                            st.session_state["portal"] = "customer"
                            st.session_state["landing_mode"] = None
                            st.rerun()
                    with c2:
                        if st.button("Back to Menu", key="landing_track_back", use_container_width=True):
                            st.session_state["landing_mode"] = "order_menu"
                            st.rerun()

                    if str(r["status"]) == "delivered":
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.markdown("#### Rate Your Experience")
                        existing_feedback = _db.get_feedback_by_order(int(r["order_id"]))
                        default_food = int(existing_feedback.iloc[0]["food_rating"]) if not existing_feedback.empty else 5
                        default_delivery = int(existing_feedback.iloc[0]["delivery_rating"]) if not existing_feedback.empty else 5
                        default_comment = (
                            str(existing_feedback.iloc[0]["comment"])
                            if not existing_feedback.empty and _pd.notna(existing_feedback.iloc[0]["comment"])
                            else ""
                        )
                        with st.form(f"landing_feedback_form_{int(r['order_id'])}"):
                            rf1, rf2 = st.columns(2)
                            with rf1:
                                food_rating = st.slider("Food Rating", 1, 5, default_food, key=f"landing_food_{int(r['order_id'])}")
                            with rf2:
                                delivery_rating = st.slider("Delivery Rating", 1, 5, default_delivery, key=f"landing_delivery_{int(r['order_id'])}")
                            feedback_comment = st.text_area(
                                "Comment (Optional)",
                                value=default_comment,
                                placeholder="Share your experience",
                                key=f"landing_comment_{int(r['order_id'])}",
                            )
                            submitted = st.form_submit_button("Submit Feedback", type="primary", use_container_width=True)
                        if submitted:
                            ok = _db.submit_feedback(
                                order_id=int(r["order_id"]),
                                customer_id=int(r["customer_id"]),
                                food_rating=int(food_rating),
                                delivery_rating=int(delivery_rating),
                                comment=feedback_comment,
                            )
                            if ok:
                                st.success("Thanks! Your feedback has been saved.")
                                st.rerun()
                            else:
                                st.error("Could not save feedback. Please try again.")

    
    st.markdown(
        """
        <div style="text-align:center;margin-top:4vh;">
          <div style="font-size:0.75rem;color:#7F1D1D;font-family:'Times New Roman', serif;
                      letter-spacing:0.05em;font-weight:bold;">
            BURGER HOUSE · PIZZA PLANET · DESI FLAMES · SUSHI SPOT
            · NOODLE REPUBLIC · WRAP &amp; ROLL · GRILL STATION · SEAFOOD HARBOUR · THE DESSERT LAB
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )



portal = st.session_state.get("portal")

if portal is None:
    _show_landing()
    st.stop()

# Keep both staff/customer portals hot with near real-time reruns.
if portal in {"customer", "staff"}:
    st_autorefresh(interval=REFRESH["PORTAL_MS"], key=f"{portal}_live_autorefresh")


if portal == "customer":
    
    st.markdown(
        "<style>section[data-testid='stSidebar']{display:none!important;}</style>",
        unsafe_allow_html=True,
    )
    
    if st.button("Back to Home", key="cust_back"):
        _clear_session(CUSTOMER_SESSION_KEYS)
        st.rerun()

    
    try:
        _exec_page_script("pages/customer_portal.py", strip_page_config=True)
    except FileNotFoundError:
        st.error("Customer portal page not found: `pages/customer_portal.py`")
    except Exception as e:
        st.error(f"Error loading customer portal: {e}")
        st.exception(e)
    st.stop()


if portal == "staff":
    import database as db

    _db_ok, _db_msg = db.ping_database_cached()
    if not _db_ok:
        st.error(_db_msg)
        st.info(
            "Create a `.env` in the project folder with `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS`, "
            "and `DB_NAME`. See `.env.example`. Ensure MySQL is running and the database exists."
        )

    name, role, branch_id, _auth_uid = require_auth()

    sidebar_logo()
    sidebar_user_panel(name, role)

    
    PAGES = {
        "admin": [
            ("", "Dashboard",  "Real-time KPIs & charts",              "pages/01_dashboard.py"),
            ("", "Orders",     "Manage & track all orders",            "pages/02_orders.py"),
            ("", "Menu",       "Items, categories & availability",     "pages/03_menu.py"),
            ("", "Inventory",  "Stock levels & alerts",                "pages/04_inventory.py"),
            ("", "Couriers",   "Couriers, zones & deliveries",         "pages/06_couriers.py"),
            ("", "Branches",   "Branches, brands & kitchens",          "pages/07_branches.py"),
            ("", "Staff",      "Schedules & shift management",         "pages/08_staff.py"),
            ("", "Payments",   "Payments, refunds & promo codes",      "pages/09_payments.py"),
            ("", "Reports",    "Analytics & performance metrics",      "pages/10_Reports.py"),
            ("", "Diagnostics","Live system health and queue checks",   "pages/11_diagnostics.py"),
        ],
        "manager": [
            ("", "Dashboard",  "Real-time KPIs & charts",              "pages/01_dashboard.py"),
            ("", "Orders",     "Manage & track orders",                "pages/02_orders.py"),
            ("", "Menu",       "Items & availability",                 "pages/03_menu.py"),
            ("", "Inventory",  "Stock levels & alerts",                "pages/04_inventory.py"),
            ("", "Couriers",   "Couriers & deliveries",                "pages/06_couriers.py"),
            ("", "Staff",      "Schedules & shifts",                   "pages/08_staff.py"),
            ("", "Payments",   "Payments & refunds",                   "pages/09_payments.py"),
            ("", "Reports",    "Analytics & performance",              "pages/10_Reports.py"),
            ("", "Diagnostics","Live system health and queue checks",   "pages/11_diagnostics.py"),
        ],
        "kitchen_staff": [
            ("", "Orders",     "Active orders to prepare",             "pages/02_orders.py"),
            ("", "Menu",       "Item availability",                    "pages/03_menu.py"),
            ("", "Inventory",  "Stock levels & alerts",                "pages/04_inventory.py"),
        ],
        "cashier": [
            ("", "Dashboard",  "Branch KPIs & activity",               "pages/01_dashboard.py"),
            ("", "Orders",     "Create & manage orders",               "pages/02_orders.py"),
            ("", "Payments",   "Payments & refunds",                   "pages/09_payments.py"),
        ],
        "courier": [
            ("", "Orders",     "My active deliveries",                 "pages/02_orders.py"),
            ("", "Couriers",   "My deliveries & zones",                "pages/06_couriers.py"),
        ],
    }

    pages = PAGES.get(role, [])
    if not pages:
        st.error(f"No pages configured for role: `{role}`")
        st.stop()

    sidebar_nav_label("Navigation")

    if "current_page"not in st.session_state:
        st.session_state["current_page"] = pages[0][1] if pages else ""

    allowed_labels = {p[1] for p in pages}
    if st.session_state["current_page"] not in allowed_labels:
        st.session_state["current_page"] = pages[0][1] if pages else ""

    for icon, label, desc, path in pages:
        is_active = st.session_state["current_page"] == label
        if st.sidebar.button(
            f"{icon}  {label}",
            key=f"nav_{label}",
            use_container_width=True,
            type="primary"if is_active else "secondary",
        ):
            st.session_state["current_page"] = label
            st.rerun()

    
    st.sidebar.markdown("<br>", unsafe_allow_html=True)
    sidebar_nav_label("Account")
    if st.sidebar.button("Sign Out", key="staff_logout", use_container_width=True):
        auth_logout()
        _clear_session(STAFF_SESSION_KEYS)
        st.rerun()

    current = st.session_state["current_page"]
    matched = next(((i, l, d, p) for i, l, d, p in pages if l == current), None)

    
    import database as _db
    import pandas as _pd
    
    
    
    
    u_res = _db.query("SELECT user_id FROM User WHERE full_name = :n AND is_active = 1 LIMIT 1", {"n": name})
    if not u_res.empty:
        uid = int(u_res.iloc[0]["user_id"])
        notifs = _db.get_unread_notifications(uid)
        
        if not notifs.empty:
            sidebar_nav_label(f"Notifications ({len(notifs)})")
            for _, n in notifs.iterrows():
                with st.sidebar.expander(f"{n['title']}", expanded=False):
                    st.write(n["message"])
                    st.caption(f"{_pd.to_datetime(n['sent_at']).strftime('%H:%M')}")
                    if st.button("Dismiss", key=f"dismiss_{n['notif_id']}", use_container_width=True):
                        _db.mark_notification_read(int(n["notif_id"]))
                        st.rerun()
            
            
            
            if "last_notif_count"not in st.session_state or len(notifs) > st.session_state["last_notif_count"]:
                st.toast(f"New Notification: {notifs.iloc[0]['title']}", icon="🔔")
                st.session_state["last_notif_count"] = len(notifs)
        else:
            st.session_state["last_notif_count"] = 0

    if not matched:
        st.error("Page not found or you don't have access.")
        st.stop()

    icon, label, desc, path = matched

    st.markdown(
        f"""
        <div style="margin-bottom:2rem;padding-bottom:1rem;border-bottom:1px solid rgba(245, 183, 161, 0.1);">
          <div style="font-family:var(--serif);font-size:2.4rem;
                      font-weight:700;color:var(--accent);text-transform:uppercase;letter-spacing:0.2em;">{label}</div>
          <div style="font-size:0.9rem;color:var(--text2);margin-top:4px;font-family:var(--sans);">{desc}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page_globals = {
        "role":            role,
        "name":            name,
        "branch_id":       branch_id,
        "_auth_name":      name,
        "_auth_role":      role,
        "_auth_branch_id": branch_id,
    }

    try:
        _exec_page_script(path, page_globals=page_globals, strip_page_config=True)
    except FileNotFoundError:
        st.error(f"Page file not found: `{path}`")
    except Exception as e:
        st.error(f"Error loading page: {e}")
        st.exception(e)
