import streamlit as st
import pandas as pd
import sys, os
from streamlit_autorefresh import st_autorefresh


_portal_dir = os.path.dirname(os.path.abspath("pages/customer_portal.py"))
_root_dir   = os.path.dirname(_portal_dir)
if _root_dir not in sys.path:
    sys.path.insert(0, _root_dir)
import database as db
from config import REFRESH
from services.order_service import create_order_atomic
db.sync_order_automation()



def _get(key, default=None):
    return st.session_state.get(key, default)

def _set(key, val):
    st.session_state[key] = val


BANK_OPTIONS = [
    "Meezan Bank",
    "HBL",
    "UBL",
    "MCB",
    "Bank Alfalah",
    "Allied Bank",
    "Askari Bank",
    "Bank Al Habib",
    "Standard Chartered",
    "Faysal Bank",
    "Soneri Bank",
    "Dubai Islamic Bank",
    "Other",
]


def render_payment_fields(prefix: str, payment_method: str):
    details = {"method": payment_method}

    if payment_method == "wallet":
        st.markdown(
            "<div style='background:#1A1A1A;border:none;padding:1.2rem;border-radius:8px;"
            "box-shadow:0 8px 24px rgba(0,0,0,0.5);'>"
            "<div style='color:#F5B7A1;font-weight:700;font-size:1rem;font-family:var(--serif);text-transform:uppercase;letter-spacing:0.1em;'>Ghost Kitchen Wallet</div>"
            "<div style='color:#A0A0A0;font-size:0.85rem;margin-top:6px;font-family:var(--sans);'>"
            "Funds will be deducted from your internal Ghost Kitchen balance."
            "</div></div>",
            unsafe_allow_html=True,
        )
        
        details["bank_name"] = "Ghost Kitchen"
        details["card_kind"] = "wallet"
        details["card_number"] = "GK-INTERNAL"
        details["card_holder"] = _get("cust_name", "Guest")
        details["wallet_provider"] = "internal"

    elif payment_method == "card":
        st.markdown(
            "<div style='font-size:0.85rem;color:#7F1D1D;margin:0.2rem 0 0.8rem 0;font-family:Times New Roman, serif;'>"
            "Card payments are processed securely upon confirmation."
            "</div>",
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        with c1:
            details["bank_name"] = st.selectbox("Bank", BANK_OPTIONS, key=f"{prefix}_bank")
            details["card_kind"] = st.selectbox("Card Type", ["debit", "credit"], key=f"{prefix}_kind")
            details["card_holder"] = st.text_input("Card Holder Name", key=f"{prefix}_holder")
        with c2:
            details["card_number"] = st.text_input(
                "Card Number",
                placeholder="XXXX XXXX XXXX 1234",
                key=f"{prefix}_number",
            )
            exp1, exp2, exp3 = st.columns([1.2, 1.2, 1])
            with exp1:
                details["expiry_month"] = st.selectbox(
                    "Expiry Month",
                    [f"{m:02d}"for m in range(1, 13)],
                    key=f"{prefix}_month",
                )
            with exp2:
                year_now = pd.Timestamp.now().year
                details["expiry_year"] = st.selectbox(
                    "Expiry Year",
                    [str(year_now + i) for i in range(10)],
                    key=f"{prefix}_year",
                )
            with exp3:
                details["cvc"] = st.text_input("CVC", max_chars=4, key=f"{prefix}_cvc")
    elif payment_method == "online":
        st.markdown(
            "<div style='font-size:0.85rem;color:#7F1D1D;margin:0.2rem 0 0.8rem 0;font-family:Times New Roman, serif;'>"
            "Online wallet payments are charged after the order is confirmed."
            "</div>",
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        with c1:
            details["provider"] = st.selectbox("Wallet", ["JazzCash", "Easypaisa"], key=f"{prefix}_provider")
        with c2:
            details["phone_number"] = st.text_input(
                "Wallet Phone Number",
                placeholder="+92-3XX-XXXXXXX",
                key=f"{prefix}_phone",
            )
    else:
        st.markdown(
            "<div style='font-size:0.85rem;color:#7F1D1D;margin-top:0.2rem;font-family:Times New Roman, serif;'>"
            "Cash on delivery will be marked paid automatically after delivery."
            "</div>",
            unsafe_allow_html=True,
        )

    return details


def validate_payment_details(payment_method: str, details: dict):
    if payment_method == "card":
        if not details.get("card_holder", "").strip():
            return False, "Please enter the card holder name."
        digits = "".join(ch for ch in details.get("card_number", "") if ch.isdigit())
        if len(digits) < 12:
            return False, "Please enter a valid card number."
        cvc = "".join(ch for ch in details.get("cvc", "") if ch.isdigit())
        if len(cvc) not in (3, 4):
            return False, "Please enter a valid CVC."
        return True, ""
    elif payment_method == "online":
        if not details.get("phone_number", "").strip():
            return False, "Please enter the JazzCash or Easypaisa phone number."
    elif payment_method == "wallet":
        return True, ""

    return True, ""



def _eta_html(notes: str):
    meta = db.get_order_meta(notes)
    if not meta:
        return ""

    lines = []
    prep_complete = db._parse_dt(meta.get("prep_complete_at"))
    delivery_eta = db._parse_dt(meta.get("delivery_eta_at"))

    if prep_complete:
        lines.append(
            f'<div style="color:#A0A0A0;font-size:0.8rem;margin-bottom:6px;font-family:var(--sans);">'
            f'Estimated Ready: <b style="color:#EAEAEA">{prep_complete.strftime("%H:%M")}</b></div>'
        )
    if delivery_eta:
        lines.append(
            f'<div style="color:#A0A0A0;font-size:0.8rem;font-family:var(--sans);">'
            f'Estimated Delivery: <b style="color:#EAEAEA">{delivery_eta.strftime("%H:%M")}</b></div>'
        )
    return "".join(lines)


def _get_order_max_prep_time(order_id: int) -> int:
    """Get max prep time for order items."""
    r = db.query("""
        SELECT MAX(mi.prep_time_min) as max_prep
        FROM Order_Item oi
        JOIN Menu_Item mi ON oi.item_id = mi.item_id
        WHERE oi.order_id = :oid
    """, {"oid": order_id})
    if r.empty or r.iloc[0]["max_prep"] is None:
        return 15
    return int(r.iloc[0]["max_prep"])


def _is_fifo_assigned(order_id: int) -> bool:
    """Check if order has courier assigned (FIFO)."""
    try:
        d = db.query("SELECT delivery_id FROM Delivery WHERE order_id = :oid", {"oid": order_id})
        return not d.empty
    except:
        return False


def _calculate_delivery_eta(status, placed_at, updated_at, order_id):
    """Calculate estimated delivery time based on current status."""
    now = pd.Timestamp.now()
    
    if status == "delivered":
        return None
    
    # Handle NaT/None values
    if placed_at is not None and pd.isna(placed_at):
        placed_at = None
    if updated_at is not None and pd.isna(updated_at):
        updated_at = None
    
    # Default remaining times by status (when timestamps not available)
    default_remaining = {
        "pending": 52,      # 30s + 2m + 20m delivery
        "confirmed": 50,    # 2m + prep + 20m
        "preparing": 40,    # prep + 20m
        "ready": 20,        # 20m delivery
        "out_for_delivery": 20,
    }
    
    # Calculate remaining time based on status
    if status == "pending":
        if placed_at is not None:
            placed = pd.to_datetime(placed_at)
            secs_in_status = (now - placed).total_seconds()
            secs_left = max(0, 30 - secs_in_status)
            total_remaining_min = (secs_left / 60) + 2 + _get_order_max_prep_time(order_id) + 20
        else:
            total_remaining_min = default_remaining["pending"]
    elif status == "confirmed":
        if updated_at is not None:
            updated = pd.to_datetime(updated_at)
            secs_in_status = (now - updated).total_seconds()
            secs_left = max(0, 120 - secs_in_status)
            total_remaining_min = (secs_left / 60) + _get_order_max_prep_time(order_id) + 20
        else:
            total_remaining_min = default_remaining["confirmed"]
    elif status == "preparing":
        if updated_at is not None:
            updated = pd.to_datetime(updated_at)
            max_prep = _get_order_max_prep_time(order_id)
            mins_in_status = (now - updated).total_seconds() / 60
            mins_left = max(0, max_prep - int(mins_in_status))
            is_fifo = _is_fifo_assigned(order_id)
            dispatch_wait = 30 if is_fifo else 20
            total_remaining_min = mins_left + dispatch_wait + 20
        else:
            total_remaining_min = default_remaining["preparing"]
    elif status == "ready":
        if updated_at is not None:
            updated = pd.to_datetime(updated_at)
            is_fifo = _is_fifo_assigned(order_id)
            wait_min = 30 if is_fifo else 20
            mins_in_status = (now - updated).total_seconds() / 60
            mins_left = max(0, wait_min - int(mins_in_status))
            total_remaining_min = mins_left + 20
        else:
            is_fifo = _is_fifo_assigned(order_id) if order_id else False
            total_remaining_min = 30 if is_fifo else default_remaining["ready"]
    elif status == "out_for_delivery":
        if updated_at is not None:
            updated = pd.to_datetime(updated_at)
            mins_in_status = (now - updated).total_seconds() / 60
            mins_left = max(0, 20 - int(mins_in_status))
            total_remaining_min = mins_left
        else:
            total_remaining_min = default_remaining["out_for_delivery"]
    else:
        return None
    
    eta = now + pd.Timedelta(minutes=total_remaining_min)
    return eta


def _render_timer(status, notes, order_id=None, placed_at=None, updated_at=None):
    now = pd.Timestamp.now()
    
    # Handle NaT/None values
    if placed_at is not None and pd.isna(placed_at):
        placed_at = None
    if updated_at is not None and pd.isna(updated_at):
        updated_at = None
    
    # Default messages for each status
    default_messages = {
        "pending": "Awaiting confirmation...",
        "confirmed": "Starting preparation...",
        "preparing": "Preparing your order...",
        "ready": "Ready for dispatch",
        "out_for_delivery": "Out for delivery",
    }
    
    timer_text = default_messages.get(status, "")
    
    if status == "pending" and placed_at is not None:
        placed = pd.to_datetime(placed_at)
        secs_in_status = (now - placed).total_seconds()
        secs_left = max(0, 30 - secs_in_status)
        if secs_left > 0:
            timer_text = f'{int(secs_left)} seconds to confirmation'
    
    elif status == "confirmed" and updated_at is not None:
        updated = pd.to_datetime(updated_at)
        secs_in_status = (now - updated).total_seconds()
        secs_left = max(0, 120 - secs_in_status)
        if secs_left > 0:
            timer_text = f'{int(secs_left)} seconds until prep starts'
    
    elif status == "preparing" and updated_at is not None and order_id:
        max_prep = _get_order_max_prep_time(order_id)
        updated = pd.to_datetime(updated_at)
        mins_in_status = (now - updated).total_seconds() / 60
        mins_left = max(0, max_prep - int(mins_in_status))
        if mins_left > 0:
            timer_text = f'{mins_left} minutes prep time remaining'
        else:
            timer_text = 'Finalizing preparation...'
    
    elif status == "ready" and updated_at is not None and order_id:
        is_fifo = _is_fifo_assigned(order_id)
        wait_min = 30 if is_fifo else 20
        updated = pd.to_datetime(updated_at)
        mins_in_status = (now - updated).total_seconds() / 60
        mins_left = max(0, wait_min - int(mins_in_status))
        if mins_left > 0:
            timer_text = f'{mins_left} minutes until dispatch'
        else:
            timer_text = 'Courier arriving...'
    
    elif status == "out_for_delivery" and updated_at is not None:
        updated = pd.to_datetime(updated_at)
        mins_in_status = (now - updated).total_seconds() / 60
        mins_left = max(0, 20 - int(mins_in_status))
        if mins_left > 0:
            timer_text = f'{mins_left} minutes delivery time remaining'
        else:
            timer_text = 'Arriving any moment!'
    
    # Always return a styled timer for active statuses
    if status in ("pending", "confirmed", "preparing", "ready", "out_for_delivery"):
        return f'''<div style="text-align:center;margin:1.5rem 0;">
            <div style="display:inline-block;background:linear-gradient(135deg,#F5B7A1 0%,#E8A990 100%);color:#000;
                        padding:16px 32px;border-radius:12px;font-weight:800;font-family:var(--serif);
                        font-size:1.1rem;letter-spacing:0.05em;box-shadow:0 12px 32px rgba(245,183,161,0.4);">
                {timer_text}
            </div>
        </div>'''
    return ""



def _card(content_html, border_color="transparent", padding="1.5rem"):
    st.markdown(
        f'<div style="background:#1A1A1A;border:none;'
        f'border-radius:10px;padding:{padding};margin-bottom:1.2rem;font-family:var(--sans);'
        f'box-shadow:0 8px 32px rgba(0,0,0,0.4);">'
        f'{content_html}</div>',
        unsafe_allow_html=True,
    )

def _section(title):
    st.markdown(
        f'<div style="font-family:var(--serif);font-size:1rem;'
        f'text-transform:uppercase;letter-spacing:0.2em;font-weight:700;'
        f'margin:2.5rem 0 1.2rem 0;color:#F5B7A1;">{title}</div>',
        unsafe_allow_html=True,
    )

def _badge(text, color="#F5B7A1"):
    bg = "#F5B7A1"if color == "#DC2626"or color == "#F5B7A1"else "#333"
    text_c = "#000"if bg == "#F5B7A1"else "#EAEAEA"
    return (
        f'<span style="display:inline-block;padding:3px 12px;border-radius:4px;'
        f'background:{bg};color:{text_c};font-size:10px;font-weight:700;'
        f'font-family:var(--serif);text-transform:uppercase;letter-spacing:0.05em;">'
        f'{text}</span>'
    )



def _step_header(step: int, total: int = 4):
    steps = ["Information", "Branch", "Order", "Payment"]
    dots = ""
    for i, s in enumerate(steps, 1):
        active = i == step
        done   = i < step
        bg_c   = "#F5B7A1"if active else ("#EAEAEA"if done else "#333")
        text_c = "#F5B7A1"if active else ("#A0A0A0"if done else "#666")
        dots  += (
            f'<span style="display:inline-flex;align-items:center;gap:10px;'
            f'font-family:var(--serif);font-size:0.75rem;font-weight:700;text-transform:uppercase;'
            f'color:{text_c};margin:0 15px;letter-spacing:0.15em;">'
            f'<span style="width:10px;height:10px;border-radius:50%;'
            f'background:{bg_c};display:inline-block;box-shadow:0 0 10px {bg_c if active else "transparent"};"></span>'
            f'{s}</span>'
        )

    st.markdown(
        f'<div style="display:flex;align-items:center;justify-content:center;'
        f'flex-wrap:wrap;gap:10px;margin-bottom:3rem;padding:1.5rem;'
        f'background:#1A1A1A;border-radius:10px;box-shadow:0 8px 32px rgba(0,0,0,0.5);">'
        f'{dots}</div>',
        unsafe_allow_html=True,
    )





def step_info():
    _step_header(1)
    
    st.markdown(
        '<div style="text-align:center;margin-bottom:3rem;">'
        '<div style="font-family:var(--serif);font-size:3rem;'
        'font-weight:700;color:#F5B7A1;text-transform:uppercase;letter-spacing:0.2em;">Welcome</div>'
        '<div style="font-size:1rem;color:#A0A0A0;margin-top:12px;font-family:var(--sans);letter-spacing:0.05em;">'
        'Experience Pakistan\'s finest culinary collective.</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    
    _section("Personal Information")
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("Full Name", value=_get("cust_name", ""), key="info_name")
    
    with col2:
        phone = st.text_input(
            "Phone Number", 
            value=_get("cust_phone", ""), 
            placeholder="+92-3XX-XXXXXXX",
            key="info_phone"
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button("Continue to Branches", use_container_width=True, type="primary"):
        if not name.strip():
            st.error("Please enter your name.")
        elif not phone.strip():
            st.error("Please enter your phone number.")
        else:
            _set("cust_name",  name.strip())
            _set("cust_phone", phone.strip())
            _set("cust_step",  2)
            st.rerun()





def step_branch():
    _step_header(2)
    _section("Select a Branch")

    cities_df = db.query("SELECT DISTINCT k.city FROM Branch br JOIN Kitchen k ON br.kitchen_id=k.kitchen_id WHERE br.status='open'ORDER BY k.city")
    cities    = ["All Cities"] + (cities_df["city"].tolist() if not cities_df.empty else [])
    sel_city  = st.selectbox("Filter by City", cities)

    where = "br.status = 'open'"
    params = {}
    if sel_city != "All Cities":
        where += "AND k.city = :city"
        params["city"] = sel_city

    branches = db.query(f"""
        SELECT br.branch_id, br.name AS branch, bd.name AS brand,
               k.city,
               TIME_FORMAT(br.opening_time,'%H:%i') AS opens,
               TIME_FORMAT(br.closing_time,'%H:%i') AS closes,
               bd.cuisine_type
        FROM Branch br
        JOIN Brand bd   ON br.brand_id   = bd.brand_id
        JOIN Kitchen k  ON br.kitchen_id = k.kitchen_id
        WHERE {where}
        ORDER BY k.city, bd.name
    """, params=params)

    if branches.empty:
        st.info("No open branches found.")
        return

    st.markdown(f'<div style="font-size:0.9rem;color:#7F1D1D;margin-bottom:1rem;font-family:Times New Roman, serif;font-weight:bold;">{len(branches)} branches currently open</div>', unsafe_allow_html=True)

    cols = st.columns(3)
    for idx, row in branches.iterrows():
        with cols[idx % 3]:
            st.markdown(
                f'<div style="background:#1A1A1A;border:none;border-radius:10px;'
                f'padding:1.5rem;border-top:4px solid #F5B7A1;font-family:var(--sans);'
                f'box-shadow:0 8px 24px rgba(0,0,0,0.4);">'
                f'<div style="font-size:1.2rem;font-family:var(--serif);'
                f'font-weight:700;color:#F5B7A1;text-transform:uppercase;letter-spacing:0.1em;">{row["brand"]}</div>'
                f'<div style="font-size:0.85rem;color:#A0A0A0;margin:6px 0;letter-spacing:0.02em;">{row["branch"]}</div>'
                f'<div style="display:flex;gap:8px;flex-wrap:wrap;margin:12px 0;">'
                f'{_badge(row["cuisine_type"], "#333")}'
                f'{_badge(row["city"], "#F5B7A1")}'
                f'</div>'
                f'<div style="font-size:0.75rem;color:#EAEAEA;font-weight:bold;text-transform:uppercase;letter-spacing:0.1em;">'
                f'Hours: {row["opens"]} – {row["closes"]}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if st.button(f"Order Now", key=f"branch_{row['branch_id']}", use_container_width=True):
                _set("cust_branch_id",   int(row["branch_id"]))
                _set("cust_branch_name", f"{row['brand']} — {row['branch']}")
                _set("cust_cart",        {})
                _set("cust_step",        3)
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Back", key="branch_back"):
        _set("cust_step", 1)
        st.rerun()





def step_menu():
    branch_id   = _get("cust_branch_id")
    branch_name = _get("cust_branch_name", "")
    cart        = _get("cust_cart", {})

    _step_header(3)

    st.markdown(
        f'<div style="margin-bottom:1.5rem;">'
        f'<div style="font-family:Times New Roman, serif;font-size:1.4rem;'
        f'font-weight:700;color:#DC2626;">{branch_name}</div>'
        f'<div style="font-size:0.9rem;color:#7F1D1D;font-family:Times New Roman, serif;">Select items to add to your order</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    items = db.query(f"""
        SELECT mi.item_id, mi.name AS item, mi.description, mi.price,
               mi.prep_time_min AS prep_min, c.name AS category
        FROM Menu_Item mi
        JOIN Category c ON mi.category_id = c.category_id
        JOIN Menu m     ON mi.menu_id = m.menu_id
        WHERE m.branch_id    = :bid
          AND m.status       = 'active'
          AND mi.is_available = 1
          AND mi.status      = 'active'
        ORDER BY c.sort_order, mi.price
    """, {"bid": branch_id})

    if items.empty:
        st.warning("No items available at this branch.")
        if st.button("Back to Branches"):
            _set("cust_step", 2)
            st.rerun()
        return

    menu_col, cart_col = st.columns([2.2, 1])

    with menu_col:
        categories = items["category"].unique()
        for cat in categories:
            _section(cat)
            cat_items = items[items["category"] == cat]
            for _, row in cat_items.iterrows():
                iid   = int(row["item_id"])
                in_cart = iid in cart
                qty_in  = cart[iid]["qty"] if in_cart else 0

                c1, c2 = st.columns([3, 1])
                with c1:
                    st.markdown(
                        f'<div style="background:#1A1A1A;border:none;'
                        f'border-radius:10px;padding:1.2rem;font-family:var(--sans);'
                        f'box-shadow:0 8px 32px rgba(0,0,0,0.5); border-left: 4px solid {"#F5B7A1"if in_cart else "transparent"};">'
                        f'<div style="display:flex;justify-content:space-between;align-items:flex-start;">'
                        f'<div style="font-size:1.1rem;font-family:var(--serif);'
                        f'font-weight:700;color:#F5B7A1;text-transform:uppercase;letter-spacing:0.1em;">{row["item"]}'
                        f'{"&nbsp;<span style=\\'color:#EAEAEA;font-size:10px;letter-spacing:0.05em;\\'>[ SELECTED ]</span>"if in_cart else ""}'
                        f'</div>'
                        f'<div style="font-size:1.1rem;font-family:var(--serif);'
                        f'font-weight:700;color:#FFFFFF;">PKR {row["price"]:,.0f}</div>'
                        f'</div>'
                        f'<div style="font-size:0.9rem;color:#A0A0A0;margin-top:8px;line-height:1.5;">{row["description"] or ""}</div>'
                        f'<div style="font-size:0.75rem;color:#EAEAEA;margin-top:10px;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;">Prep Time: {row["prep_min"]} min</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                with c2:
                    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
                    if in_cart:
                        a, b, c_ = st.columns(3)
                        with a:
                            if st.button("−", key=f"minus_{iid}"):
                                if cart[iid]["qty"] > 1:
                                    cart[iid]["qty"] -= 1
                                else:
                                    del cart[iid]
                                _set("cust_cart", cart)
                                st.rerun()
                        with b:
                            st.markdown(
                                f'<div style="text-align:center;font-family:Times New Roman, serif;'
                                f'font-size:1.1rem;color:#111827;padding-top:6px;font-weight:700;">{qty_in}</div>',
                                unsafe_allow_html=True,
                            )
                        with c_:
                            if st.button("+", key=f"plus_{iid}"):
                                cart[iid]["qty"] += 1
                                _set("cust_cart", cart)
                                st.rerun()
                    else:
                        if st.button("Add", key=f"add_{iid}", use_container_width=True):
                            cart[iid] = {
                                "name":  row["item"],
                                "price": float(row["price"]),
                                "qty":   1,
                            }
                            _set("cust_cart", cart)
                            st.rerun()

    with cart_col:
        st.markdown(
            '<div style="position:sticky;top:1rem;">'
            '<div style="font-family:Times New Roman, serif;font-size:0.9rem;'
            'text-transform:uppercase;letter-spacing:0.1em;color:#DC2626;font-weight:bold;'
            'margin-bottom:1rem;">Your Selection</div>',
            unsafe_allow_html=True,
        )

        if not cart:
            st.markdown(
                '<div style="background:#FFF;border:1px solid #FECACA;border-radius:8px;'
                'padding:1.5rem;text-align:center;color:#7F1D1D;font-family:Times New Roman, serif;'
                'font-size:1rem;">Selection is empty</div>',
                unsafe_allow_html=True,
            )
        else:
            subtotal = 0.0
            for iid, ci in cart.items():
                line = ci["price"] * ci["qty"]
                subtotal += line
                st.markdown(
                    f'<div style="background:#1A1A1A;border:none;border-radius:6px;'
                    f'padding:1rem;margin-bottom:8px;display:flex;box-shadow:0 4px 12px rgba(0,0,0,0.3);'
                    f'justify-content:space-between;font-family:var(--sans);font-size:0.9rem;">'
                    f'<span style="color:#EAEAEA;font-weight:600;">{ci["name"]} ×{ci["qty"]}</span>'
                    f'<span style="color:#F5B7A1;font-weight:700;">PKR {line:,.0f}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            st.markdown(
                f'<div style="background:#F5B7A1;border:none;border-radius:8px;'
                f'padding:1.2rem;margin-top:15px;font-family:var(--serif);'
                f'box-shadow:0 8px 24px rgba(245, 183, 161, 0.2);">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                f'<span style="font-size:0.8rem;color:#000;text-transform:uppercase;font-weight:800;letter-spacing:0.1em;">Subtotal</span>'
                f'<span style="font-size:1.3rem;font-weight:800;color:#000;">PKR {subtotal:,.0f}</span>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Proceed to Checkout", use_container_width=True, type="primary"):
                _set("cust_step", 4)
                st.rerun()

            if st.button("Clear Selection", use_container_width=True):
                _set("cust_cart", {})
                st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Back to Branches", key="menu_back"):
        _set("cust_step", 2)
        st.rerun()





def step_checkout():
    branch_id   = _get("cust_branch_id")
    branch_name = _get("cust_branch_name", "")
    cart        = _get("cust_cart", {})
    cust_name   = _get("cust_name", "")
    cust_phone  = _get("cust_phone", "")

    _step_header(4)

    if not cart:
        st.warning("Selection is empty.")
        if st.button("Back to Menu"):
            _set("cust_step", 3)
            st.rerun()
        return

    subtotal = sum(ci["price"] * ci["qty"] for ci in cart.values())

    co1, co2 = st.columns([1.4, 1])

    with co1:
        _section("Delivery Information")
        street = st.text_input("Street / Building", placeholder="e.g. 14A Khayaban-e-Iqbal")
        area   = st.text_input("Area / Neighbourhood", placeholder="e.g. Clifton Block 5")

        zones_df = db.query("""
            SELECT z.zone_id, z.name AS zone_name, z.city, z.delivery_fee
            FROM Zone z
            JOIN Branch_Zone bz ON bz.zone_id = z.zone_id
            WHERE bz.branch_id = :bid AND bz.is_active = 1
            ORDER BY z.city, z.name
        """, {"bid": branch_id})

        if zones_df.empty:
            st.warning("No delivery zones configured for this branch.")
            return

        zone_labels = zones_df.apply(lambda r: f"{r['zone_name']} — {r['city']} (PKR {r['delivery_fee']:,.0f})", axis=1).tolist()
        zone_sel    = st.selectbox("Delivery Zone", zone_labels)
        zone_idx    = zone_labels.index(zone_sel)
        zone_row    = zones_df.iloc[zone_idx]
        delivery_fee = float(zone_row["delivery_fee"])
        zone_id      = int(zone_row["zone_id"])
        city         = zone_row["city"]

        _section("Promo Code")
        promo_code = st.text_input("Promo Code (Optional)", placeholder="e.g. WELCOME10")
        discount_amt = 0.0
        promo_id_val = None
        if promo_code.strip():
            promo = db.query("SELECT promo_id, discount_type, discount_value, min_order_amt, is_active FROM Promo_Code WHERE code = :code",
                             {"code": promo_code.strip().upper()})
            if not promo.empty:
                p = promo.iloc[0]
                if p["is_active"] and subtotal >= float(p["min_order_amt"]):
                    promo_id_val = int(p["promo_id"])
                    if p["discount_type"] == "percentage":
                        discount_amt = round(subtotal * float(p["discount_value"]) / 100, 2)
                    else:
                        discount_amt = float(p["discount_value"])
                    st.success(f"Promo applied — PKR {discount_amt:,.0f} off!")
        
        
        _section("Loyalty Rewards")
        points_balance = db.get_customer_points(cust_phone)
        redeem_points = 0
        if points_balance > 0:
            st.markdown(
                f'<div style="background:rgba(245, 183, 161, 0.05);border:1px dashed #F5B7A1;'
                f'border-radius:8px;padding:1rem;margin-bottom:1rem;">'
                f'<div style="color:#F5B7A1;font-weight:700;font-size:0.9rem;">You have {points_balance} points!</div>'
                f'<div style="color:#A0A0A0;font-size:0.8rem;">1 point = 1 PKR discount.</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            use_loyalty = st.checkbox(f"Redeem points (Up to {min(points_balance, int(subtotal))} points)", value=False)
            if use_loyalty:
                redeem_points = min(points_balance, int(subtotal - discount_amt))
                st.success(f"Loyalty discount: PKR {redeem_points:,.0f}")
        else:
            st.markdown(
                f'<div style="color:#666;font-size:0.8rem;font-style:italic;">'
                f'No loyalty points available for {cust_phone}. Earn 1 point for every 100 PKR spent!</div>',
                unsafe_allow_html=True,
            )

        _section("Payment Method")
        payment_method = st.selectbox("Method", ["cash", "card", "wallet", "online"])
        payment_details = render_payment_fields("cust_checkout", payment_method)

    with co2:
        _section("Order Summary")
        total = subtotal - discount_amt - redeem_points + delivery_fee
        _card(
            f'<div style="font-family:var(--sans);">'
            f'<div style="font-size:1.1rem;font-weight:700;color:#F5B7A1;margin-bottom:12px;font-family:var(--serif);text-transform:uppercase;letter-spacing:0.1em;">{branch_name}</div>'
            + "".join(f'<div style="display:flex;justify-content:space-between;font-size:0.9rem;color:#EAEAEA;margin-bottom:8px;"><span>{ci["name"]} ×{ci["qty"]}</span><span style="font-weight:700;color:#FFFFFF;">PKR {ci["price"] * ci["qty"]:,.0f}</span></div>'for ci in cart.values())
            + f'<div style="border-top:1px solid rgba(255,255,255,0.05);margin:12px 0;"></div>'
            f'<div style="display:flex;justify-content:space-between;font-size:0.9rem;color:#A0A0A0;margin-bottom:6px;"><span>Subtotal</span><span>PKR {subtotal:,.0f}</span></div>'
            + (f'<div style="display:flex;justify-content:space-between;font-size:0.9rem;color:#F5B7A1;font-weight:700;margin-bottom:6px;"><span>Promo Discount</span><span>- PKR {discount_amt:,.0f}</span></div>'if discount_amt > 0 else "")
            + (f'<div style="display:flex;justify-content:space-between;font-size:0.9rem;color:#F5B7A1;font-weight:700;margin-bottom:6px;"><span>Loyalty Discount</span><span>- PKR {redeem_points:,.0f}</span></div>'if redeem_points > 0 else "")
            + f'<div style="display:flex;justify-content:space-between;font-size:0.9rem;color:#A0A0A0;"><span>Delivery</span><span>PKR {delivery_fee:,.0f}</span></div>'
            + f'<div style="border-top:2px solid #F5B7A1;margin:12px 0;"></div>'
            f'<div style="display:flex;justify-content:space-between;font-size:1.2rem;font-weight:800;color:#F5B7A1;font-family:var(--serif);"><span>Total</span><span>PKR {total:,.0f}</span></div>'
            f'</div>'
        )

        if st.button("Place Your Order", use_container_width=True, type="primary"):
            if not street.strip() or not area.strip():
                st.error("Please fill in the delivery address.")
                return
            valid, err = validate_payment_details(payment_method, payment_details)
            if not valid:
                st.error(err)
                return

            item_ids = [int(iid) for iid in cart.keys()]
            if not item_ids:
                max_prep = 15
            else:
                placeholders = ", ".join([f":i{idx}"for idx in range(len(item_ids))])
                p_map = {f"i{idx}": iid for idx, iid in enumerate(item_ids)}
                prep_query = db.query(f"SELECT MAX(prep_time_min) as max_p FROM Menu_Item WHERE item_id IN ({placeholders})", p_map)
                max_prep = int(prep_query.iloc[0]['max_p']) if not prep_query.empty and pd.notna(prep_query.iloc[0]['max_p']) else 15
            notes_str = f"Auto-generated | Max Prep: {max_prep}m"

            
            
            
            
            total_discount = discount_amt + redeem_points
            final_notes = f"{notes_str} | Loyalty Redeemed: {redeem_points}"if redeem_points > 0 else notes_str
            create_result = create_order_atomic(
                cust_name=cust_name,
                cust_phone=cust_phone,
                branch_id=int(branch_id),
                street=street.strip(),
                area=area.strip(),
                city=city,
                zone_id=int(zone_id),
                promo_id_val=promo_id_val,
                subtotal=float(subtotal),
                total_discount=float(total_discount),
                delivery_fee=float(delivery_fee),
                total=float(total),
                notes=final_notes,
                cart=cart,
                payment_method=payment_method,
                payment_details=payment_details,
            )
            order_id = create_result.order_id
            customer_id = create_result.customer_id
            address_id = create_result.address_id

            if order_id and redeem_points > 0:
                
                try:
                    db.call_procedure("sp_redeem_loyalty_points", [customer_id, redeem_points, order_id])
                except Exception as e:
                    st.error("Failed to redeem loyalty points via stored procedure.")

            if not order_id:
                st.error(f"Failed to create order record. {create_result.error or 'Please try again.'}")
                return

            
            db.notify_branch(
                branch_id, 
                "New Order!", 
                f"Order #{order_id} has been placed for PKR {total:,.0f}."
            )

            
            import courier_assignment as ca
            ca.assign_courier_to_order(order_id, address_id)

            _set("cust_order_id", order_id)
            _set("cust_step", 5)
            st.rerun()





STATUS_PROGRESS = {
    "pending":          (1, "#B45309"),
    "confirmed":        (2, "#DC2626"),
    "preparing":        (3, "#000000"),
    "ready":            (4, "#000000"),
    "out_for_delivery": (5, "#DC2626"),
    "delivered":        (6, "#059669"),
    "cancelled":        (0, "#DC2626"),
}

def step_track():
    _step_header(4)
    order_id = _get("cust_order_id")
    cust_name = _get("cust_name", "Guest")

    st.markdown(
        f'<div style="background:#1A1A1A;border:none;'
        f'border-radius:10px;padding:2rem;text-align:center;margin-bottom:2rem;font-family:var(--serif);'
        f'box-shadow:0 8px 32px rgba(0,0,0,0.5);">'
        f'<div style="font-size:1.8rem;font-weight:800;color:#F5B7A1;margin-bottom:10px;letter-spacing:0.15em;">ORDER #{order_id}</div>'
        f'<div style="font-size:0.8rem;color:#A0A0A0;text-transform:uppercase;letter-spacing:0.2em;font-weight:700;">'
        f'Live Status Tracking</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    _section("Status Information")
    terminal_statuses = {"delivered", "cancelled"}
    _cur = db.query("SELECT status FROM `Order` WHERE order_id = :oid", {"oid": order_id})
    if _cur.empty:
        st.warning("Order not found.")
        return
    status = str(_cur.iloc[0]["status"])

    col_r, col_h = st.columns([1, 3])
    with col_r:
        if st.button("Refresh Status", key="refresh_track"): st.rerun()
    with col_h:
        if status not in terminal_statuses:
            st.markdown("<div style='font-family:var(--sans);font-size:0.8rem;color:#A0A0A0;padding-top:12px;font-style:italic;'>Status refreshes every 15 seconds</div>", unsafe_allow_html=True)


    order = db.query(f"""
        SELECT o.order_id, o.customer_id, o.status, o.total_amount, o.placed_at, o.updated_at,
               o.subtotal, o.discount_amt, o.delivery_fee, o.notes,
               br.name AS branch, bd.name AS brand,
               p.method AS pay_method, p.status AS pay_status, p.transaction_ref,
               ca.street, ca.area, ca.city
        FROM `Order` o
        JOIN Branch br ON o.branch_id = br.branch_id
        JOIN Brand bd  ON br.brand_id = bd.brand_id
        JOIN Customer_Address ca ON o.address_id = ca.address_id
        LEFT JOIN Payment p ON p.order_id = o.order_id
        WHERE o.order_id = :oid
    """, {"oid": order_id})

    if order.empty:
        st.warning("Order details not found.")
        return

    row = order.iloc[0]
    notes = row["notes"] if pd.notna(row["notes"]) else ""
    
    
    items_df = db.query(f"""
        SELECT oi.quantity, oi.unit_price, mi.name 
        FROM Order_Item oi
        JOIN Menu_Item mi ON oi.item_id = mi.item_id
        WHERE oi.order_id = :oid
    """, {"oid": order_id})

    # Debug: ensure timer renders
    timer_result = _render_timer(status, notes, order_id=order_id, placed_at=row["placed_at"], updated_at=row["updated_at"])
    if not timer_result:
        timer_result = f'<div style="text-align:center;margin:1.5rem 0;"><div style="display:inline-block;background:#F5B7A1;color:#000;padding:16px 32px;border-radius:12px;font-weight:800;font-family:var(--serif);font-size:1.1rem;">Status: {status.upper()}</div></div>'
    st.markdown(timer_result, unsafe_allow_html=True)

    step_n, color = STATUS_PROGRESS.get(status, (0, "#111827"))
    steps_list = [("pending","Placed"), ("confirmed","Confirmed"), ("preparing","Preparing"), ("ready","Ready"), ("out_for_delivery","On Way"), ("delivered","Delivered")]

    if status == "cancelled":
        st.markdown('<div style="background:#1A1A1A;border-left:4px solid #F5B7A1;border-radius:8px;padding:1.5rem;text-align:center;font-family:var(--serif);color:#F5B7A1;font-weight:700;font-size:1.1rem;text-transform:uppercase;letter-spacing:0.1em;box-shadow:0 8px 24px rgba(0,0,0,0.5);">Order Cancelled</div>', unsafe_allow_html=True)
    else:
        dots_html = '<div style="display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:0;margin-bottom:2rem;padding:0 1rem;">'
        for i, (_, s_label) in enumerate(steps_list, 1):
            done, active = i < step_n, i == step_n
            c_ = "#F5B7A1"if (active or done) else "#333"
            text_c = "#EAEAEA"if (active or done) else "#666"
            dots_html += f'<div style="display:flex;flex-direction:column;align-items:center;min-width:90px;margin:0 5px;"><div style="width:32px;height:32px;border-radius:50%;background:{c_};display:flex;align-items:center;justify-content:center;font-size:0.8rem;font-weight:800;color:{"#000"if (done or active) else "#999"};box-shadow:0 0 15px {c_ if active else "transparent"};">{""if done else str(i)}</div><div style="font-size:0.7rem;color:{text_c};margin-top:8px;font-family:var(--serif);text-align:center;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;">{s_label}</div></div>'
            if i < len(steps_list): dots_html += f'<div style="flex:1;height:2px;background:{"#F5B7A1"if done else "#333"};min-width:30px;margin-bottom:28px;"></div>'
        dots_html += '</div>'
        st.markdown(dots_html, unsafe_allow_html=True)
        st.markdown(f'<div style="text-align:center;margin-bottom:2rem;"><span style="display:inline-block;padding:8px 24px;border-radius:6px;background:#F5B7A1;color:#000;font-family:var(--serif);font-weight:800;font-size:0.9rem;text-transform:uppercase;letter-spacing:0.1em;box-shadow:0 8px 24px rgba(245, 183, 161, 0.3);">{status.replace("_","")}</span></div>', unsafe_allow_html=True)

        
        if status in ("pending", "confirmed", "preparing", "ready", "out_for_delivery"):
            import courier_assignment as ca
            batch_info = ca.get_order_batch_info(order_id)
            if batch_info:
                batch_html = f'''
                <div style="background:#2A2A2A;border-left:4px solid #10B981;border-radius:8px;padding:1.5rem;margin:1.5rem 0;font-family:var(--sans);font-size:0.9rem;">
                    <div style="color:#10B981;font-weight:700;margin-bottom:1rem;text-transform:uppercase;letter-spacing:0.05em;"> Delivery Details (Batch Mode)</div>
                    <div style="color:#E0E0E0;margin-bottom:0.5rem;"><strong>Courier:</strong> {batch_info.get('courier_name', 'N/A')}</div>
                    <div style="color:#E0E0E0;margin-bottom:0.5rem;"><strong>Area:</strong> {batch_info.get('city', 'N/A')}</div>
                    <div style="color:#E0E0E0;margin-bottom:0.5rem;"><strong>Batch Size:</strong> {batch_info.get('batch_size', 1)} orders for efficient delivery</div>
                    <div style="color:#A0A0A0;font-size:0.85rem;margin-top:1rem;font-style:italic;">Batch delivery reduces costs and environmental impact. Waiting time adjusted based on pickup sequence.</div>
                </div>
                '''
                st.markdown(batch_html, unsafe_allow_html=True)

    
    if status in ("pending", "confirmed"):
        st.markdown("<br>", unsafe_allow_html=True)
        col_cancel, col_space = st.columns([1, 2])
        with col_cancel:
            if st.button("Cancel Order", use_container_width=True, type="secondary"):
                
                cust = db.query("SELECT customer_id FROM Customer WHERE phone = :phone", {"phone": _get('cust_phone')})
                if not cust.empty:
                    cust_id = int(cust.iloc[0]["customer_id"])
                    success, msg, refund_amt = db.cancel_order_with_refund(order_id, cust_id, "Customer requested cancellation")
                    if success:
                        st.success(f"Order cancelled successfully! Refund: PKR {refund_amt:,.0f}")
                        st.rerun()
                    else:
                        st.error(f"{msg}")
                else:
                    st.error("Could not process cancellation")
    elif status in ("preparing", "ready", "out_for_delivery"):
        st.info("Order cannot be cancelled after preparation has started. Contact support for assistance.")

    if status == "delivered":
        st.markdown("<br>", unsafe_allow_html=True)
        _section("Rate Your Delivery")
        existing_feedback = db.get_feedback_by_order(int(order_id))
        default_food = int(existing_feedback.iloc[0]["food_rating"]) if not existing_feedback.empty else 5
        default_delivery = int(existing_feedback.iloc[0]["delivery_rating"]) if not existing_feedback.empty else 5
        default_comment = (
            str(existing_feedback.iloc[0]["comment"])
            if not existing_feedback.empty and pd.notna(existing_feedback.iloc[0]["comment"])
            else ""
        )

        with st.form("feedback_form"):
            f1, f2 = st.columns(2)
            with f1:
                food_rating = st.slider("Food Rating", min_value=1, max_value=5, value=default_food)
            with f2:
                delivery_rating = st.slider("Delivery Rating", min_value=1, max_value=5, value=default_delivery)
            feedback_comment = st.text_area(
                "Comments (Optional)",
                value=default_comment,
                placeholder="Tell us about your experience.",
            )
            submit_feedback = st.form_submit_button("Submit Rating", type="primary", use_container_width=True)

        if submit_feedback:
            ok = db.submit_feedback(
                order_id=int(order_id),
                customer_id=int(row["customer_id"]),
                food_rating=int(food_rating),
                delivery_rating=int(delivery_rating),
                comment=feedback_comment,
            )
            if ok:
                st.success("Thank you. Your feedback has been saved.")
                st.rerun()
            else:
                st.error("Could not save feedback. Please try again.")

    st.markdown("<br>", unsafe_allow_html=True)

    
    d1, d2, d3 = st.columns(3)
    
    with d1:
        items_html = "".join([f'<div style="display:flex;justify-content:space-between;font-size:0.85rem;color:#EAEAEA;margin-bottom:4px;"><span>{r["name"]} ×{r["quantity"]}</span><span>PKR {r["unit_price"]*r["quantity"]:,.0f}</span></div>'for _,r in items_df.iterrows()])
        _card(f'<div style="font-family:var(--sans);">'
              f'<div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.15em;color:#F5B7A1;margin-bottom:12px;font-weight:700;font-family:var(--serif);">Order Content</div>'
              f'{items_html}'
              f'<div style="border-top:1px solid #333;margin:8px 0;"></div>'
              f'<div style="display:flex;justify-content:space-between;color:#F5B7A1;font-weight:700;font-size:0.95rem;"><span>Total</span><span>PKR {row["total_amount"]:,.0f}</span></div>'
              f'</div>')
              
    with d2:
        _card(f'<div style="font-family:var(--sans);">'
              f'<div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.15em;color:#F5B7A1;margin-bottom:12px;font-weight:700;font-family:var(--serif);">Delivery To</div>'
              f'<div style="color:#EAEAEA;font-size:0.9rem;font-weight:600;margin-bottom:4px;">{row["street"]}</div>'
              f'<div style="color:#A0A0A0;font-size:0.85rem;">{row["area"]}, {row["city"]}</div>'
              f'<div style="margin-top:12px;font-size:0.75rem;color:#666;font-style:italic;">Customer: {cust_name}</div>'
              f'</div>')
              
    with d3:
        eta = _calculate_delivery_eta(status, row["placed_at"], row["updated_at"], order_id)
        eta_html = f'<div style="color:#F5B7A1;font-size:0.9rem;margin-top:10px;font-weight:700;">Est. Delivery: {eta.strftime("%H:%M")}</div>' if eta else ''
        _card(f'<div style="font-family:var(--sans);">'
              f'<div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.15em;color:#F5B7A1;margin-bottom:12px;font-weight:700;font-family:var(--serif);">Order Status</div>'
              f'<div style="color:#EAEAEA;font-size:0.9rem;margin-bottom:6px;">Branch: <b style="color:#F5B7A1">{row["brand"]}</b></div>'
              f'<div style="color:#A0A0A0;font-size:0.85rem;margin-bottom:6px;">Placed: {pd.to_datetime(row["placed_at"]).strftime("%H:%M")}</div>'
              f'<div style="color:#A0A0A0;font-size:0.85rem;">Payment: {row["pay_method"].upper()}</div>'
              f'{eta_html}'
              f'</div>')

    st.info("Need help with your order? Call our support at **0800-GHOST** or use the live chat.")

    
    cust_phone = _get("cust_phone")
    if cust_phone:
        _section("Order History")
        history = db.query("""
            SELECT o.order_id, o.status, o.total_amount, o.placed_at, bd.name AS brand
            FROM `Order` o
            JOIN Customer c ON o.customer_id = c.customer_id
            JOIN Branch br ON o.branch_id = br.branch_id
            JOIN Brand bd ON br.brand_id = bd.brand_id
            WHERE c.phone = :phone AND o.order_id != :oid
            ORDER BY o.placed_at DESC LIMIT 5
        """, {"phone": cust_phone, "oid": order_id})
        if not history.empty:
            for _, h in history.iterrows():
                _card(f'<div style="display:flex;justify-content:space-between;align-items:center;font-family:var(--sans);">'
                      f'<div>'
                      f'<div style="font-weight:700;color:#EAEAEA;font-size:0.9rem;">{h["brand"]} — Order #{h["order_id"]}</div>'
                      f'<div style="font-size:0.75rem;color:#A0A0A0;">{pd.to_datetime(h["placed_at"]).strftime("%d %b, %H:%M")} · {h["status"].upper()}</div>'
                      f'</div>'
                      f'<div style="font-weight:700;color:#F5B7A1;">PKR {h["total_amount"]:,.0f}</div>'
                      f'</div>', padding="0.8rem 1.2rem")
        else:
            st.caption("No previous orders found for this phone number.")

    _section("Track Another Order")
    tid = st.number_input("Order ID", min_value=1, step=1, value=int(order_id), key="track_id_input")
    if st.button("Track Different Order", use_container_width=True): 
        _set("cust_order_id", int(tid))
        st.rerun()

    if st.button("Start New Order", use_container_width=True, type="primary"):
        for k in ["cust_step", "cust_cart", "cust_order_id"]: st.session_state.pop(k, None)
        _set("cust_step", 2); st.rerun()

    if status not in terminal_statuses:
        st_autorefresh(interval=REFRESH["TRACKING_MS"], key=f"cust_track_refresh_{order_id}")


step = _get("cust_step", 1)
if step == 1: step_info()
elif step == 2: step_branch()
elif step == 3: step_menu()
elif step == 4: step_checkout()
elif step == 5: step_track()
else: _set("cust_step", 1); st.rerun()
