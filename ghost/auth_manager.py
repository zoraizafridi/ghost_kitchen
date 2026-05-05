"""
auth_manager.py  —  Ghost Kitchen authentication & session management
Fixes:
  - "adeelbuttpk" login issue (username lookup by email OR username)
  - Real-time shift start on login
  - Branch/city context stored in session
"""

from __future__ import annotations

import hashlib
import logging
from datetime import datetime, time
from typing import Optional, Tuple

import bcrypt
import streamlit as st

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Default shift end times per role (24-hour)
# ---------------------------------------------------------------------------
ROLE_SHIFT_HOURS: dict[str, time] = {
    "admin":         time(23, 59),
    "manager":       time(22, 0),
    "kitchen_staff": time(20, 0),
    "cashier":       time(21, 0),
    "courier":       time(23, 0),
}

ROLE_SHIFT_NAMES: dict[str, str] = {
    "admin": "Admin Shift",
    "manager": "Manager Shift",
    "kitchen_staff": "Kitchen Shift",
    "cashier": "Cashier Shift",
    "courier": "Courier Shift",
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _import_db():
    """Lazy import to avoid circular deps."""
    import database as db  # noqa: F401
    return db


def _get_user_by_identifier(identifier: str):
    """
    Look up a user by email OR by the part of the email before '@'.
    This fixes the 'adeelbuttpk' login issue — some users may type their
    username prefix rather than the full email address.
    """
    db = _import_db()
    identifier = identifier.strip()

    # Try exact email match first
    row = db.query(
        """
        SELECT u.user_id, u.full_name, u.email, u.password_hash,
               u.branch_id, u.is_active,
               r.name AS role
        FROM User u
        JOIN User_Role_Map urm ON urm.user_id = u.user_id
        JOIN Role r             ON r.role_id   = urm.role_id
        WHERE LOWER(u.email) = LOWER(:id)
        LIMIT 1
        """,
        {"id": identifier},
    )
    if not row.empty:
        return row.iloc[0]

    # Fallback: match email prefix (username portion before '@')
    row = db.query(
        """
        SELECT u.user_id, u.full_name, u.email, u.password_hash,
               u.branch_id, u.is_active,
               r.name AS role
        FROM User u
        JOIN User_Role_Map urm ON urm.user_id = u.user_id
        JOIN Role r             ON r.role_id   = urm.role_id
        WHERE LOWER(SUBSTRING_INDEX(u.email, '@', 1)) = LOWER(:id)
        LIMIT 1
        """,
        {"id": identifier},
    )
    if not row.empty:
        return row.iloc[0]

    return None


def _get_user_context_by_id(user_id: int):
    """Load the latest role/branch context for an already authenticated user."""
    db = _import_db()
    row = db.query(
        """
        SELECT u.user_id, u.full_name, u.email, u.branch_id, u.is_active,
               r.name AS role
        FROM User u
        JOIN User_Role_Map urm ON urm.user_id = u.user_id
        JOIN Role r             ON r.role_id   = urm.role_id
        WHERE u.user_id = :uid
        ORDER BY CASE r.name
            WHEN 'admin' THEN 1
            WHEN 'manager' THEN 2
            WHEN 'kitchen_staff' THEN 3
            WHEN 'cashier' THEN 4
            WHEN 'courier' THEN 5
            ELSE 99
        END, r.name
        LIMIT 1
        """,
        {"uid": int(user_id)},
    )
    if row.empty:
        return None
    return row.iloc[0]


def _verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        # Fallback for demo/legacy SHA-256 hashes
        return hashlib.sha256(plain.encode()).hexdigest() == hashed


def _get_branch_city(branch_id: Optional[int]) -> Optional[str]:
    if not branch_id:
        return None
    db = _import_db()
    row = db.query(
        "SELECT k.city FROM Branch b JOIN Kitchen k ON b.kitchen_id = k.kitchen_id WHERE b.branch_id = :bid LIMIT 1",
        {"bid": branch_id},
    )
    if row.empty:
        return None
    return str(row.iloc[0]["city"])


def _get_courier_city(user_id: int) -> Optional[str]:
    """Couriers operate city-wide; look up their zone city."""
    db = _import_db()
    row = db.query(
        """
        SELECT z.city
        FROM Courier c
        JOIN Courier_Zone cz ON cz.courier_id = c.courier_id
        JOIN Zone z           ON z.zone_id     = cz.zone_id
        WHERE c.user_id = :uid
        LIMIT 1
        """,
        {"uid": user_id},
    )
    if not row.empty:
        return str(row.iloc[0]["city"])
    # Fallback: use branch city
    row2 = db.query(
        """
        SELECT k.city
        FROM User u
        JOIN Branch br  ON u.branch_id    = br.branch_id
        JOIN Kitchen k  ON br.kitchen_id  = k.kitchen_id
        WHERE u.user_id = :uid LIMIT 1
        """,
        {"uid": user_id},
    )
    return str(row2.iloc[0]["city"]) if not row2.empty else None


# ---------------------------------------------------------------------------
# Shift management
# ---------------------------------------------------------------------------

def _start_shift(user_id: int, role: str):
    """
    Record shift start in Staff_Schedule using NOW().
    Idempotent: does not duplicate if a row already exists for today.
    """
    db = _import_db()
    today = datetime.now().date().isoformat()
    existing = db.query(
        "SELECT assignment_id FROM Staff_Schedule WHERE user_id = :uid AND date = :d LIMIT 1",
        {"uid": user_id, "d": today},
    )
    if not existing.empty:
        return  # already recorded today

    shift_end = ROLE_SHIFT_HOURS.get(role, time(23, 59))
    shift_end_str = shift_end.strftime("%H:%M:%S")
    shift_name = ROLE_SHIFT_NAMES.get(role, "General Shift")

    db.execute(
        """
        INSERT INTO Staff_Schedule (user_id, branch_id, shift_name, date, start_time, end_time, status, notes)
        SELECT u.user_id,
               COALESCE(u.branch_id, (SELECT branch_id FROM Branch ORDER BY branch_id LIMIT 1)),
               :shift_name,
               :date,
               TIME(NOW()),
               :shift_end,
               'scheduled',
               'Auto-started on login'
        FROM User u
        WHERE u.user_id = :uid
        """,
        {"uid": user_id, "date": today, "shift_end": shift_end_str, "shift_name": shift_name},
    )
    logger.info("[SHIFT] Started shift for user_id=%s role=%s on %s", user_id, role, today)


def check_and_complete_shifts():
    """
    Called on every page load. Marks shifts as 'completed' when NOW() >= shift_end.
    Works even if the user is inactive — server-side time check.
    """
    db = _import_db()
    db.execute(
        """
        UPDATE Staff_Schedule
        SET status = 'completed'
        WHERE status = 'scheduled'
          AND date = CURDATE()
          AND TIME(NOW()) >= end_time
        """
    )


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

def login(identifier: str, password: str) -> Tuple[bool, str]:
    """
    Authenticate a staff member. Returns (success, message).
    On success, populates st.session_state with all auth context.
    """
    db = _import_db()
    user = _get_user_by_identifier(identifier)

    if user is None:
        return False, "Account not found. Check your email or username."

    if not bool(user.get("is_active", False)):
        return False, "Account is inactive. Contact your administrator."

    if not _verify_password(password, str(user["password_hash"])):
        return False, "Incorrect password."

    user_id  = int(user["user_id"])
    role     = str(user["role"])
    name     = str(user["full_name"])
    branch_id = int(user["branch_id"]) if user.get("branch_id") is not None else None

    # Resolve city context
    if role == "courier":
        city = _get_courier_city(user_id)
    else:
        city = _get_branch_city(branch_id)

    # Populate session
    st.session_state["auth_user_id"]  = user_id
    st.session_state["auth_name"]     = name
    st.session_state["auth_role"]     = role
    st.session_state["auth_branch_id"]= branch_id
    st.session_state["auth_city"]     = city
    st.session_state["auth_logged_in"]= True

    # Start real-time shift
    _start_shift(user_id, role)

    # Audit
    db.log_audit_event(
        actor_user_id=user_id,
        event_type="staff_login",
        entity_type="User",
        entity_id=user_id,
        details_json={"role": role, "branch_id": branch_id, "city": city},
    )

    logger.info("[AUTH] Login OK: user_id=%s role=%s branch=%s city=%s", user_id, role, branch_id, city)
    return True, f"Welcome, {name}!"


def logout():
    for key in list(st.session_state.keys()):
        if key.startswith("auth_"):
            del st.session_state[key]
    st.session_state["auth_logged_in"] = False


# ---------------------------------------------------------------------------
# require_auth — drop-in replacement for every page
# ---------------------------------------------------------------------------

def require_auth(allowed_roles: Optional[list] = None):
    """
    Enforce authentication on a page.
    Returns (name, role, branch_id, user_id) if authenticated.
    Renders login form and st.stop()s otherwise.
    """
    # Run background shift-completion check on every page load
    try:
        check_and_complete_shifts()
    except Exception:
        pass  # Never block UI due to shift check failure

    required_keys = ("auth_logged_in", "auth_role", "auth_name", "auth_user_id")
    has_complete_auth = all(key in st.session_state for key in required_keys) and bool(
        st.session_state.get("auth_logged_in")
    )

    if not has_complete_auth:
        # Recover gracefully from partial / stale session state instead of crashing.
        logout()
        _render_login_page()
        st.stop()

    user_id = st.session_state.get("auth_user_id")
    current_user = None
    try:
        if user_id is not None:
            current_user = _get_user_context_by_id(int(user_id))
    except Exception:
        current_user = None

    if current_user is None or not bool(current_user.get("is_active", False)):
        logout()
        _render_login_page()
        st.stop()

    role = str(current_user["role"])
    name = str(current_user["full_name"])
    branch_id = int(current_user["branch_id"]) if current_user.get("branch_id") is not None else None
    city = _get_courier_city(int(user_id)) if role == "courier" else _get_branch_city(branch_id)

    # Keep session context in sync with live database values.
    st.session_state["auth_role"] = role
    st.session_state["auth_name"] = name
    st.session_state["auth_branch_id"] = branch_id
    st.session_state["auth_city"] = city

    if allowed_roles and role not in allowed_roles:
        st.error(f"Access denied. This page requires: {', '.join(allowed_roles)}.")
        st.stop()

    return name, role, branch_id, user_id


def get_session_city() -> Optional[str]:
    return st.session_state.get("auth_city")


def validate_staff_password_policy(password: str) -> Tuple[bool, str]:
    text = str(password or "")
    if len(text) < 8:
        return False, "Password must be at least 8 characters long."
    if text.lower() == text or text.upper() == text:
        return False, "Password must include both uppercase and lowercase letters."
    if not any(ch.isdigit() for ch in text):
        return False, "Password must include at least one number."
    return True, ""


# ---------------------------------------------------------------------------
# Login page UI
# ---------------------------------------------------------------------------

def _render_login_page():
    from styles import inject_css
    inject_css()

    st.markdown(
        """
        <div style="max-width:420px;margin:6rem auto 0 auto;text-align:center;">
          <div style="font-family:var(--serif);font-size:2.4rem;font-weight:700;
                      color:var(--accent);letter-spacing:0.3em;text-transform:uppercase;">
            GHOST KITCHEN
          </div>
          <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.4em;
                      color:var(--text2);margin-top:0.5rem;font-family:var(--sans);">
            Staff Portal
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    with st.form("login_form", clear_on_submit=False):
        identifier = st.text_input(
            "Email or Username",
            placeholder="e.g. adeelbuttpk  or  adeel@ghost.com",
            key="login_id",
        )
        password = st.text_input("Password", type="password", key="login_pw")
        submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)

    if submitted:
        if not identifier or not password:
            st.error("Please enter your email/username and password.")
        else:
            ok, msg = login(identifier.strip(), password)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Back to Home", key="staff_login_back_home", use_container_width=True):
        logout()
        st.session_state.pop("portal", None)
        st.session_state.pop("landing_mode", None)
        st.rerun()
