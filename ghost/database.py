"""
database.py  —  Ghost Kitchen data layer
Additions in this refactor:
  • get_kpis(branch_id, role) — branch-scoped KPIs for Manager/Cashier/Kitchen
  • get_dashboard_trends(branch_id, role) — scoped trends
  • All existing functions retained, audit/logging unchanged
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any, Callable, List, Optional, Tuple
from urllib.parse import quote_plus

import math
import pandas as pd
import sqlalchemy
import streamlit as st
from sqlalchemy import text
from dotenv import load_dotenv

from config import AUTOMATION, REFRESH

# ── Bootstrap ──────────────────────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(dotenv_path=os.path.join(BASE_DIR, ".env"), override=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "managedonot123")
DB_NAME = os.getenv("DB_NAME", "ghost_kitchen")

LIVE_CACHE_TTL_SECONDS    = REFRESH["LIVE_CACHE_TTL_SECONDS"]
PO_AUTO_RECEIVE_MINUTES   = AUTOMATION["PO_AUTO_RECEIVE_MINUTES"]
ORDER_FORCE_DELIVER_MINUTES = AUTOMATION["ORDER_FORCE_DELIVER_MINUTES"]
COURIER_MAX_ACTIVE_ORDERS   = AUTOMATION["COURIER_MAX_ACTIVE_ORDERS"]
DELIVERY_MINUTES = 20
AUTO_META_PREFIX = "[[AUTO_META]]"

DEFAULT_KPIS = {
    "total_revenue": 0,
    "total_orders": 0,
    "active_orders": 0,
    "avg_rating": 0,
    "total_customers": 0,
    "low_stock_count": 0,
    "pending_refunds": 0,
    "active_branches": 0,
    "feedback_rows": 0,
    "customers_with_feedback": 0,
}

_engine = None


# ── Engine ─────────────────────────────────────────────────────────────────

def _build_url(host, port, user, password, database):
    u = quote_plus(str(user))
    p = quote_plus(str(password))
    return f"mysql+pymysql://{u}:{p}@{host}:{port}/{database}"


def get_engine():
    global _engine
    if _engine is None:
        _engine = sqlalchemy.create_engine(
            _build_url(DB_HOST, DB_PORT, DB_USER, DB_PASS, DB_NAME),
            pool_pre_ping=True,
            pool_recycle=3600,
            pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
            max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")),
        )
    return _engine


def reset_engine():
    global _engine
    _engine = None
    try:
        _invalidate_read_caches()
    except Exception:
        pass
    try:
        st.cache_data.clear()
    except Exception:
        pass


# ── Low-level helpers ──────────────────────────────────────────────────────

def _coerce_sql_params(params: Optional[dict]) -> dict:
    if not params:
        return {}
    out: dict = {}
    for k, v in params.items():
        if v is None:
            out[k] = None
        elif isinstance(v, Decimal):
            out[k] = float(v)
        elif isinstance(v, datetime):
            out[k] = v.isoformat(sep=" ", timespec="seconds")
        elif isinstance(v, date):
            out[k] = v.isoformat()
        elif hasattr(v, "item") and not isinstance(v, (bytes, str, bytearray)):
            try:
                out[k] = v.item()
            except Exception:
                out[k] = v
        else:
            out[k] = v
    return out


def build_where_clause(clauses: Optional[List[str]]) -> str:
    cleaned = [str(c).strip() for c in (clauses or []) if str(c).strip()]
    if not cleaned:
        return "1=1"
    return " AND ".join(cleaned)


@dataclass
class QueryOutcome:
    ok: bool
    dataframe: pd.DataFrame
    error: Optional[str] = None

    @property
    def empty(self) -> bool:
        return self.dataframe.empty


def query_ex(sql: str, params: Optional[dict] = None) -> QueryOutcome:
    try:
        bind = _coerce_sql_params(params)
        with get_engine().connect() as conn:
            df = pd.read_sql(text(sql), conn, params=bind)
        return QueryOutcome(True, df, None)
    except Exception as e:
        logger.error("[DB ERROR] %s", e)
        return QueryOutcome(False, pd.DataFrame(), str(e))


def query(sql: str, params: dict = None) -> pd.DataFrame:
    return query_ex(sql, params).dataframe


def execute(sql: str, params: dict = None) -> bool:
    try:
        bind = _coerce_sql_params(params)
        with get_engine().begin() as conn:
            conn.execute(text(sql), bind)
        _invalidate_read_caches()
        return True
    except Exception as e:
        logger.error("[DB EXEC ERROR] %s", e)
        return False


def execute_get_id(sql: str, params: dict = None) -> Optional[int]:
    try:
        bind = _coerce_sql_params(params)
        with get_engine().begin() as conn:
            r = conn.execute(text(sql), bind)
            lid = r.lastrowid
        _invalidate_read_caches()
        return lid if lid else None
    except Exception as e:
        logger.error("[DB EXEC_ID ERROR] %s", e)
        return None


def scalar(sql: str, params: dict = None):
    try:
        bind = _coerce_sql_params(params)
        with get_engine().connect() as conn:
            r = conn.execute(text(sql), bind)
            row = r.fetchone()
            return row[0] if row else None
    except Exception as e:
        logger.error("[DB SCALAR ERROR] %s", e)
        return None


def call_procedure(name: str, args: list) -> bool:
    try:
        with get_engine().begin() as conn:
            formatted_args = []
            for a in args:
                if isinstance(a, str):
                    escaped = a.replace("'", "''")
                    formatted_args.append(f"'{escaped}'")
                else:
                    formatted_args.append(str(a))
            placeholders = ", ".join(formatted_args)
            conn.execute(text(f"CALL {name}({placeholders})"))
        _invalidate_read_caches()
        return True
    except Exception as e:
        logger.error("[PROC ERROR] %s: %s", name, e)
        return False


# ── Cache invalidation ─────────────────────────────────────────────────────

def _invalidate_read_caches() -> None:
    candidates: List[Callable[..., Any]] = [
        revenue_ledger_available,
        get_kpis,
        get_dashboard_trends,
        get_db_health_counts,
        get_branches,
        get_brands,
        get_categories,
        get_all_ingredients,
    ]
    for fn in candidates:
        try:
            fn.clear()
        except Exception:
            pass


_invalidate_cached_reads = _invalidate_read_caches  # backward-compat alias


# ── Logging & observability ────────────────────────────────────────────────

def log_system_error(source: str, error_message: str, context_json: dict = None):
    if not source or not error_message:
        return
    try:
        with get_engine().begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO System_Error_Log (source, error_message, context_json) "
                    "VALUES (:source, :error_message, :context_json)"
                ),
                {
                    "source": source[:120],
                    "error_message": error_message[:4000],
                    "context_json": json.dumps(context_json or {}, ensure_ascii=True),
                },
            )
    except Exception:
        logger.error(f"[SYSTEM ERROR FALLBACK] {source}: {error_message}")


AUDIT_EVENTS = frozenset({
    "order_status_changed", "order_cancelled", "refund_approved", "refund_rejected",
    "manual_reconcile", "manual_fifo_assignment", "manual_po_auto_receive",
    "staff_hired", "staff_status_changed", "staff_password_reset",
    "staff_fired", "staff_rehired",
    "po_auto_received", "staff_login", "purchase_order_placed",
    "shift_completed",
})


def log_audit_event(
    actor_user_id: int,
    event_type: str,
    entity_type: str,
    entity_id: Optional[int] = None,
    details_json: dict = None,
    *,
    severity: str = "info",
):
    if not event_type or not entity_type:
        return
    payload = dict(details_json or {})
    if severity:
        payload["_severity"] = str(severity)[:32]
    if event_type not in AUDIT_EVENTS:
        payload.setdefault("_unlisted_event", True)
    try:
        actor_id = actor_user_id
        if not actor_id or int(actor_id) <= 0:
            fallback = query_ex(
                "SELECT u.user_id FROM User u JOIN User_Role_Map urm ON urm.user_id = u.user_id "
                "JOIN Role r ON r.role_id = urm.role_id WHERE u.is_active = 1 "
                "ORDER BY CASE r.name WHEN 'admin' THEN 1 WHEN 'manager' THEN 2 ELSE 99 END, u.user_id LIMIT 1"
            )
            if fallback.ok and not fallback.empty:
                actor_id = int(fallback.dataframe.iloc[0]["user_id"])
            else:
                return
        with get_engine().begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO Audit_Log (actor_user_id, event_type, entity_type, entity_id, details_json) "
                    "VALUES (:actor_user_id, :event_type, :entity_type, :entity_id, :details_json)"
                ),
                {
                    "actor_user_id": int(actor_id),
                    "event_type": event_type[:100],
                    "entity_type": entity_type[:100],
                    "entity_id": int(entity_id) if entity_id is not None else None,
                    "details_json": json.dumps(payload, ensure_ascii=True),
                },
            )
    except Exception as e:
        log_system_error("database.log_audit_event", str(e), {"event_type": event_type})


# ── Health ─────────────────────────────────────────────────────────────────

def ping_database() -> Tuple[bool, str]:
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, ""
    except Exception as e:
        msg = str(e)
        low = msg.lower()
        if "2003" in msg or "10061" in msg or "actively refused" in low:
            return False, f"Cannot reach MySQL at {DB_HOST}:{DB_PORT}."
        if "1045" in msg or "access denied" in low:
            return False, "Database login failed. Check DB_USER / DB_PASS in .env."
        if "1049" in msg or "unknown database" in low:
            return False, f"Database `{DB_NAME}` does not exist."
        return False, f"Database error: {msg[:400]}"


@st.cache_data(ttl=20)
def ping_database_cached() -> Tuple[bool, str]:
    return ping_database()


@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def revenue_ledger_available() -> bool:
    check = query_ex(
        "SELECT COUNT(*) AS cnt FROM information_schema.tables "
        "WHERE table_schema = DATABASE() AND table_name = 'Revenue'"
    )
    if not check.ok or check.empty:
        return False
    return int(check.dataframe.iloc[0]["cnt"]) > 0


def reporting_views_available() -> bool:
    check = query_ex(
        "SELECT COUNT(*) AS cnt FROM information_schema.views "
        "WHERE table_schema = DATABASE() "
        "AND table_name IN ('v_courier_performance','v_branch_daily_revenue')"
    )
    if not check.ok or check.empty:
        return False
    return int(check.dataframe.iloc[0]["cnt"]) >= 2


# ── Branch-scoped KPIs ─────────────────────────────────────────────────────

@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_kpis(branch_id: Optional[int] = None, role: str = "admin") -> dict:
    """
    Return KPIs scoped to branch_id for non-admin roles.
    Admin sees system-wide totals.
    """
    is_admin = (role == "admin")

    # Revenue sub-query
    if revenue_ledger_available():
        if is_admin:
            rev_sql = """
                SELECT COALESCE(SUM(
                    CASE
                        WHEN txn_type = 'order_revenue'              THEN ABS(amount)
                        WHEN txn_type IN ('po_expense','other_expense') THEN -ABS(amount)
                        ELSE amount
                    END
                ), 0) FROM Revenue
            """
        else:
            rev_sql = f"""
                SELECT COALESCE(SUM(
                    CASE
                        WHEN txn_type = 'order_revenue'              THEN ABS(amount)
                        WHEN txn_type IN ('po_expense','other_expense') THEN -ABS(amount)
                        ELSE amount
                    END
                ), 0) FROM Revenue WHERE branch_id = {int(branch_id or 0)}
            """
    else:
        if is_admin:
            rev_sql = "SELECT COALESCE(SUM(total_amount),0) FROM `Order` WHERE status='delivered'"
        else:
            rev_sql = f"SELECT COALESCE(SUM(total_amount),0) FROM `Order` WHERE status='delivered' AND branch_id={int(branch_id or 0)}"

    # Build branch filters for remaining metrics
    bf = "" if is_admin else f"AND branch_id = {int(branch_id or 0)}"
    order_bf = "" if is_admin else f"AND o.branch_id = {int(branch_id or 0)}"

    customer_sql = (
        "(SELECT COUNT(*) FROM Customer WHERE is_active=1)"
        if is_admin
        else f"(SELECT COUNT(DISTINCT o.customer_id) FROM `Order` o WHERE o.branch_id = {int(branch_id or 0)})"
    )

    sql = f"""
    SELECT
        ({rev_sql}) AS total_revenue,
        (SELECT COUNT(*) FROM `Order` WHERE 1=1 {bf}) AS total_orders,
        (SELECT COUNT(*) FROM `Order` WHERE status IN ('pending','confirmed','preparing','ready','out_for_delivery') {bf}) AS active_orders,
        (SELECT ROUND(AVG((f.food_rating+f.delivery_rating)/2),2)
         FROM Feedback f JOIN `Order` o ON o.order_id=f.order_id WHERE 1=1 {order_bf}) AS avg_rating,
        {customer_sql} AS total_customers,
        (SELECT COUNT(*) FROM Inventory inv WHERE inv.alert_triggered=1 AND inv.alert_resolved=0
         {'AND inv.branch_id = ' + str(int(branch_id or 0)) if not is_admin else ''}) AS low_stock_count,
        (SELECT COUNT(*) FROM Refund r JOIN Payment p ON r.payment_id=p.payment_id
         JOIN `Order` o ON p.order_id=o.order_id WHERE r.status='pending' {order_bf}) AS pending_refunds,
        (SELECT COUNT(*) FROM Branch WHERE status='open'
         {'AND branch_id = ' + str(int(branch_id or 0)) if not is_admin else ''}) AS active_branches,
        (SELECT COUNT(*) FROM Feedback f JOIN `Order` o ON o.order_id=f.order_id WHERE 1=1 {order_bf}) AS feedback_rows,
        (SELECT COUNT(DISTINCT f.customer_id) FROM Feedback f JOIN `Order` o ON o.order_id=f.order_id WHERE 1=1 {order_bf}) AS customers_with_feedback
    """

    out = query_ex(sql)
    if not out.ok:
        logger.warning("[get_kpis] %s", out.error)
        return DEFAULT_KPIS.copy()
    if out.empty:
        return DEFAULT_KPIS.copy()
    return {**DEFAULT_KPIS, **out.dataframe.iloc[0].to_dict()}


@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_dashboard_trends(branch_id: Optional[int] = None, role: str = "admin") -> dict:
    is_admin = (role == "admin")
    bf = "" if is_admin else f"AND branch_id = {int(branch_id or 0)}"
    order_bf = "" if is_admin else f"AND o.branch_id = {int(branch_id or 0)}"

    if revenue_ledger_available():
        rev_bf = "" if is_admin else f"AND branch_id = {int(branch_id or 0)}"
        sql = f"""
        SELECT
            (SELECT COALESCE(SUM(CASE WHEN txn_type='order_revenue' THEN ABS(amount)
                                      WHEN txn_type IN('po_expense','other_expense') THEN -ABS(amount)
                                      ELSE amount END),0)
             FROM Revenue WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) {rev_bf}) AS rev_cur,
            (SELECT COALESCE(SUM(CASE WHEN txn_type='order_revenue' THEN ABS(amount)
                                      WHEN txn_type IN('po_expense','other_expense') THEN -ABS(amount)
                                      ELSE amount END),0)
             FROM Revenue WHERE created_at >= DATE_SUB(NOW(), INTERVAL 14 DAY)
               AND created_at < DATE_SUB(NOW(), INTERVAL 7 DAY) {rev_bf}) AS rev_prev,
            (SELECT COUNT(*) FROM `Order` WHERE placed_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) {bf}) AS ord_cur,
            (SELECT COUNT(*) FROM `Order` WHERE placed_at >= DATE_SUB(NOW(), INTERVAL 14 DAY)
               AND placed_at < DATE_SUB(NOW(), INTERVAL 7 DAY) {bf}) AS ord_prev,
            (SELECT ROUND(AVG((food_rating+delivery_rating)/2),2) FROM Feedback f JOIN `Order` o ON o.order_id=f.order_id
             WHERE f.submitted_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) {order_bf}) AS rate_cur,
            (SELECT ROUND(AVG((food_rating+delivery_rating)/2),2) FROM Feedback f JOIN `Order` o ON o.order_id=f.order_id
             WHERE f.submitted_at >= DATE_SUB(NOW(), INTERVAL 14 DAY)
               AND f.submitted_at < DATE_SUB(NOW(), INTERVAL 7 DAY) {order_bf}) AS rate_prev
        """
    else:
        sql = f"""
        SELECT
            (SELECT COALESCE(SUM(total_amount),0) FROM `Order` WHERE status='delivered'
               AND placed_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) {bf}) AS rev_cur,
            (SELECT COALESCE(SUM(total_amount),0) FROM `Order` WHERE status='delivered'
               AND placed_at >= DATE_SUB(NOW(), INTERVAL 14 DAY)
               AND placed_at < DATE_SUB(NOW(), INTERVAL 7 DAY) {bf}) AS rev_prev,
            (SELECT COUNT(*) FROM `Order` WHERE placed_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) {bf}) AS ord_cur,
            (SELECT COUNT(*) FROM `Order` WHERE placed_at >= DATE_SUB(NOW(), INTERVAL 14 DAY)
               AND placed_at < DATE_SUB(NOW(), INTERVAL 7 DAY) {bf}) AS ord_prev,
            (SELECT ROUND(AVG((f.food_rating+f.delivery_rating)/2),2) FROM Feedback f JOIN `Order` o ON o.order_id=f.order_id
             WHERE f.submitted_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) {order_bf}) AS rate_cur,
            (SELECT ROUND(AVG((f.food_rating+f.delivery_rating)/2),2) FROM Feedback f JOIN `Order` o ON o.order_id=f.order_id
             WHERE f.submitted_at >= DATE_SUB(NOW(), INTERVAL 14 DAY)
               AND f.submitted_at < DATE_SUB(NOW(), INTERVAL 7 DAY) {order_bf}) AS rate_prev
        """

    out = query_ex(sql)
    if not out.ok or out.empty:
        return {}
    row = out.dataframe.iloc[0].to_dict()

    def _pct(cur, prev):
        try:
            c, p = float(cur or 0), float(prev or 0)
        except (TypeError, ValueError):
            return None
        if p == 0:
            return None if c == 0 else 100.0
        return round((c - p) / p * 100.0, 1)

    def _abs(cur, prev):
        try:
            return round(float(cur or 0) - float(prev or 0), 2)
        except (TypeError, ValueError):
            return None

    return {
        "revenue_delta_pct": _pct(row.get("rev_cur"), row.get("rev_prev")),
        "orders_delta_pct":  _pct(row.get("ord_cur"), row.get("ord_prev")),
        "rating_delta":      _abs(row.get("rate_cur"), row.get("rate_prev")),
        "rev_cur":           row.get("rev_cur"),
        "rev_prev":          row.get("rev_prev"),
    }


# ── Cached lookups ─────────────────────────────────────────────────────────

@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_branches():
    return query(
        "SELECT b.branch_id, b.name, b.status, k.city "
        "FROM Branch b JOIN Kitchen k ON b.kitchen_id=k.kitchen_id ORDER BY b.name"
    )


@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_brands():
    return query("SELECT brand_id, name, cuisine_type, status FROM Brand ORDER BY name")


@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_categories():
    return query("SELECT category_id, name, sort_order FROM Category ORDER BY sort_order, name")


@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_all_ingredients():
    return query("SELECT ingredient_id, name, unit FROM Ingredient ORDER BY name")


@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_supplier_catalog(supplier_id: int):
    return query(
        "SELECT sp.ingredient_id, i.name, i.unit, sp.unit_cost "
        "FROM Supplier_Price sp JOIN Ingredient i ON sp.ingredient_id=i.ingredient_id "
        "WHERE sp.supplier_id = :sid ORDER BY i.name",
        {"sid": supplier_id},
    )


@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_supplier_candidate_ingredients(supplier_id: int):
    return query(
        "SELECT i.ingredient_id, i.name, i.unit FROM Ingredient i ORDER BY i.name",
    )


@st.cache_data(ttl=LIVE_CACHE_TTL_SECONDS)
def get_db_health_counts():
    return query(
        """
        SELECT
            (SELECT COUNT(*) FROM `Order`) AS orders,
            (SELECT COUNT(*) FROM Customer WHERE is_active = 1) AS customers,
            (SELECT COUNT(*) FROM Feedback) AS feedback,
            (SELECT COUNT(*) FROM Staff_Schedule) AS schedules,
            (SELECT COUNT(*) FROM Menu_Item WHERE status = 'active') AS menu_items,
            (SELECT COUNT(*) FROM Refund WHERE status = 'pending') AS pending_refunds
        """
    )

def ping_db_ms() -> Optional[float]:
    started = datetime.now()
    ok, _ = ping_database()
    if not ok:
        return None
    return round((datetime.now() - started).total_seconds() * 1000.0, 1)


def _parse_dt(value) -> Optional[datetime]:
    if value in (None, "", "None"):
        return None
    if isinstance(value, datetime):
        return value
    ts = pd.to_datetime(value, errors="coerce")
    if pd.isna(ts):
        return None
    return ts.to_pydatetime()


def get_order_meta(notes: Optional[str]) -> dict:
    text = str(notes or "")
    if AUTO_META_PREFIX not in text:
        return {}
    raw = text.split(AUTO_META_PREFIX, 1)[1].strip()
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except Exception:
        return {}


def payment_transaction_ref(payment_method: str, payment_details: Optional[dict] = None) -> str:
    payload = json.dumps(payment_details or {}, sort_keys=True, ensure_ascii=True)
    digest = hashlib.sha256(f"{payment_method}|{payload}|{datetime.now().isoformat()}".encode("utf-8")).hexdigest()
    return f"{str(payment_method or 'payment').upper()[:8]}-{digest[:12]}"


def payment_status_for_order(method: str, order_status: str) -> Tuple[str, Optional[datetime]]:
    method = str(method or "").lower()
    order_status = str(order_status or "").lower()
    if method == "cash":
        if order_status == "delivered":
            return "completed", datetime.now()
        return "pending", None
    if order_status in ("cancelled", "failed"):
        return "failed", None
    if order_status == "delivered":
        return "completed", datetime.now()
    return "pending", None


def get_customer_points(phone: str) -> int:
    points = scalar(
        "SELECT points_balance FROM Customer WHERE phone = :phone LIMIT 1",
        {"phone": str(phone or "").strip()},
    )
    return int(points or 0)


def get_unread_notifications(user_id: int, recipient_type: str = "user") -> pd.DataFrame:
    return query(
        """
        SELECT notif_id, title, message, channel, is_read, sent_at
        FROM Notification
        WHERE recipient_type = :rtype
          AND recipient_id = :rid
          AND is_read = 0
        ORDER BY sent_at DESC, notif_id DESC
        LIMIT 25
        """,
        {"rtype": recipient_type, "rid": int(user_id)},
    )


def mark_notification_read(notif_id: int) -> bool:
    return execute(
        "UPDATE Notification SET is_read = 1 WHERE notif_id = :nid",
        {"nid": int(notif_id)},
    )


def notify_branch(branch_id: int, title: str, message: str, channel: str = "in_app") -> bool:
    staff = query(
        """
        SELECT DISTINCT u.user_id
        FROM User u
        JOIN User_Role_Map urm ON urm.user_id = u.user_id
        JOIN Role r ON r.role_id = urm.role_id
        WHERE u.is_active = 1
          AND u.branch_id = :bid
          AND r.name IN ('admin', 'manager', 'kitchen_staff', 'cashier')
        """,
        {"bid": int(branch_id)},
    )
    if staff.empty:
        return True
    try:
        with get_engine().begin() as conn:
            for _, row in staff.iterrows():
                conn.execute(
                    text(
                        """
                        INSERT INTO Notification (recipient_type, recipient_id, title, message, channel, is_read, sent_at)
                        VALUES ('user', :rid, :title, :message, :channel, 0, NOW())
                        """
                    ),
                    {
                        "rid": int(row["user_id"]),
                        "title": str(title)[:150],
                        "message": str(message),
                        "channel": str(channel or "in_app"),
                    },
                )
        _invalidate_read_caches()
        return True
    except Exception as e:
        logger.error("[notify_branch] %s", e)
        return False


def initialize_branch_inventory(branch_id: int) -> int:
    branch_id = int(branch_id)
    recipe_rows = query(
        """
        SELECT r.ingredient_id,
               GREATEST(ROUND(MAX(r.quantity_needed) * 10, 3), 1) AS reorder_level,
               GREATEST(ROUND(MAX(r.quantity_needed) * 25, 3), 5) AS reorder_quantity
        FROM Menu m
        JOIN Menu_Item mi ON mi.menu_id = m.menu_id
        JOIN Recipe r ON r.item_id = mi.item_id
        WHERE m.branch_id = :bid
        GROUP BY r.ingredient_id
        """,
        {"bid": branch_id},
    )
    if recipe_rows.empty:
        return 0

    inserted = 0
    for _, row in recipe_rows.iterrows():
        ok = execute(
            """
            INSERT INTO Inventory (branch_id, ingredient_id, quantity_on_hand, reorder_level, reorder_quantity)
            SELECT :bid, :iid, 0, :rl, :rq
            FROM DUAL
            WHERE NOT EXISTS (
                SELECT 1 FROM Inventory inv
                WHERE inv.branch_id = :bid AND inv.ingredient_id = :iid
            )
            """,
            {
                "bid": branch_id,
                "iid": int(row["ingredient_id"]),
                "rl": float(row["reorder_level"] or 1),
                "rq": float(row["reorder_quantity"] or 5),
            },
        )
        if ok:
            inserted += 1
    return inserted


def backfill_missing_branch_inventory() -> int:
    branches = query("SELECT branch_id FROM Branch ORDER BY branch_id")
    total_inserted = 0
    for _, row in branches.iterrows():
        total_inserted += initialize_branch_inventory(int(row["branch_id"]))
    return total_inserted


def trigger_alerts_for_low_stock() -> bool:
    ok1 = execute(
        """
        UPDATE Inventory
        SET alert_triggered = 1,
            alert_resolved = 0,
            qty_at_alert = quantity_on_hand,
            alerted_at = COALESCE(alerted_at, NOW())
        WHERE quantity_on_hand <= reorder_level
          AND alert_triggered = 0
        """
    )
    ok2 = execute(
        """
        UPDATE Inventory
        SET alert_resolved = 1,
            alert_resolved_at = COALESCE(alert_resolved_at, NOW())
        WHERE alert_triggered = 1
          AND alert_resolved = 0
          AND quantity_on_hand > reorder_level
        """
    )
    return bool(ok1 and ok2)


def reconcile_courier_availability() -> bool:
    busy = execute(
        """
        UPDATE Courier c
        SET is_available = 0
        WHERE EXISTS (
            SELECT 1
            FROM Delivery d
            WHERE d.courier_id = c.courier_id
              AND d.status IN ('assigned', 'picked_up')
        )
        """
    )
    free = execute(
        """
        UPDATE Courier c
        SET is_available = 1
        WHERE NOT EXISTS (
            SELECT 1
            FROM Delivery d
            WHERE d.courier_id = c.courier_id
              AND d.status IN ('assigned', 'picked_up')
        )
        """
    )
    return bool(busy and free)


def reconcile_loyalty_balances() -> bool:
    delivered = query(
        """
        SELECT customer_id, FLOOR(COALESCE(SUM(total_amount), 0) / 100) AS earned_points
        FROM `Order`
        WHERE status = 'delivered'
        GROUP BY customer_id
        """
    )
    customers = query("SELECT customer_id, total_redeemed FROM Customer")
    if customers.empty:
        return True
    earned_map = {
        int(row["customer_id"]): int(row["earned_points"] or 0)
        for _, row in delivered.iterrows()
    }
    success = True
    for _, row in customers.iterrows():
        cid = int(row["customer_id"])
        earned = earned_map.get(cid, 0)
        redeemed = int(row["total_redeemed"] or 0)
        success = execute(
            """
            UPDATE Customer
            SET total_earned = :earned,
                points_balance = GREATEST(:earned - :redeemed, 0),
                loyalty_updated_at = NOW()
            WHERE customer_id = :cid
            """,
            {"earned": earned, "redeemed": redeemed, "cid": cid},
        ) and success
    return success


def apply_staff_schedule_attendance_rules(actor_user_id: Optional[int] = None) -> bool:
    absent = execute(
        """
        UPDATE Staff_Schedule
        SET status = 'absent'
        WHERE status = 'scheduled'
          AND date < CURDATE()
        """
    )
    completed = execute(
        """
        UPDATE Staff_Schedule
        SET status = 'completed'
        WHERE status = 'scheduled'
          AND date = CURDATE()
          AND TIME(NOW()) >= end_time
        """
    )
    return bool(absent and completed)


def _get_user_branch_city(user_id: int) -> Optional[str]:
    row = query(
        """
        SELECT k.city
        FROM User u
        JOIN Branch br ON br.branch_id = u.branch_id
        JOIN Kitchen k ON k.kitchen_id = br.kitchen_id
        WHERE u.user_id = :uid
        LIMIT 1
        """,
        {"uid": int(user_id)},
    )
    if row.empty:
        return None
    return str(row.iloc[0]["city"])


# ── Payment helpers ────────────────────────────────────────────────────────

def set_refund_status(refund_id: int, new_status: str, actor_user_id: int) -> tuple:
    if new_status not in ("approved", "rejected"):
        return False, "Invalid status"
    pending = query(
        "SELECT r.refund_id, r.payment_id, r.amount, r.status, p.amount AS payment_amount "
        "FROM Refund r JOIN Payment p ON p.payment_id = r.payment_id "
        "WHERE r.refund_id = :rid LIMIT 1",
        {"rid": int(refund_id)},
    )
    if pending.empty:
        return False, "Refund not found"
    r0 = pending.iloc[0]
    if str(r0["status"]).lower() != "pending":
        return False, "Refund is not pending"

    rid = int(r0["refund_id"])
    pid = int(r0["payment_id"])
    amt = float(r0["amount"])
    pay_amt = float(r0["payment_amount"])

    if new_status == "rejected":
        ok = execute("UPDATE Refund SET status='rejected', resolved_at=NOW() WHERE refund_id=:rid AND status='pending'", {"rid": rid})
        if ok:
            log_audit_event(actor_user_id, "refund_rejected", "Refund", rid, {}, severity="warning")
        return (True, "Refund rejected.") if ok else (False, "Update failed")

    ok = execute("UPDATE Refund SET status='approved', resolved_at=NOW() WHERE refund_id=:rid AND status='pending'", {"rid": rid})
    if not ok:
        return False, "Could not approve refund"
    if amt + 0.01 >= pay_amt:
        execute("UPDATE Payment SET status='refunded', paid_at=COALESCE(paid_at,NOW()) WHERE payment_id=:pid", {"pid": pid})
    log_audit_event(actor_user_id, "refund_approved", "Refund", rid, {"amount": amt, "payment_id": pid})
    return True, "Refund approved."


# ── Order helpers ──────────────────────────────────────────────────────────

def update_order_status(order_id: int, new_status: str, user_id: int = 0) -> bool:
    VALID_TRANSITIONS = {
        "pending":          {"confirmed", "cancelled"},
        "confirmed":        {"preparing", "cancelled"},
        "preparing":        {"ready"},
        "ready":            {"out_for_delivery"},
        "out_for_delivery": {"delivered"},
        "delivered":        set(),
        "cancelled":        set(),
    }
    row = query("SELECT status FROM `Order` WHERE order_id = :oid LIMIT 1", {"oid": order_id})
    if row.empty:
        return False
    current = str(row.iloc[0]["status"])
    if new_status not in VALID_TRANSITIONS.get(current, set()):
        logger.warning("[update_order_status] Invalid transition %s→%s for order %s", current, new_status, order_id)
        return False

    ok = execute(
        "UPDATE `Order` SET status=:s, updated_at=NOW() WHERE order_id=:oid",
        {"s": new_status, "oid": order_id},
    )
    if ok:
        _sync_delivery_state(order_id, new_status)
        log_audit_event(user_id or 0, "order_status_changed", "Order", order_id,
                        {"from": current, "to": new_status})
    return ok


def _sync_delivery_state(order_id: int, target_status: str):
    if target_status == "picked_up":
        execute(
            "UPDATE Delivery SET status='picked_up', picked_up_at=COALESCE(picked_up_at,NOW()) "
            "WHERE order_id=:oid AND status='assigned'", {"oid": order_id}
        )
    elif target_status == "delivered":
        execute(
            "UPDATE Delivery SET status='delivered', delivered_at=COALESCE(delivered_at,NOW()) "
            "WHERE order_id=:oid AND status IN ('assigned','picked_up')", {"oid": order_id}
        )
        execute(
            "UPDATE Courier c JOIN Delivery d ON d.courier_id=c.courier_id "
            "SET c.is_available=1 WHERE d.order_id=:oid "
            "AND NOT EXISTS (SELECT 1 FROM Delivery d2 WHERE d2.courier_id=c.courier_id "
            "AND d2.status IN ('assigned','picked_up'))", {"oid": order_id}
        )


def cancel_order_with_refund(order_id: int, user_id: int, reason: str = "Cancelled") -> tuple:
    order = query_ex(
        "SELECT o.order_id, o.status, o.total_amount, p.payment_id, p.status AS pay_status, p.method "
        "FROM `Order` o LEFT JOIN Payment p ON p.order_id=o.order_id WHERE o.order_id=:oid",
        {"oid": order_id},
    )
    if not order.ok or order.empty:
        return False, "Order not found", 0
    row = order.dataframe.iloc[0]
    current_status = str(row["status"])
    if current_status in ("preparing", "ready", "out_for_delivery", "delivered"):
        return False, "Cannot cancel after preparation started", 0
    if current_status == "cancelled":
        return False, "Already cancelled", 0

    ok = execute(
        "UPDATE `Order` SET status='cancelled', updated_at=NOW() WHERE order_id=:oid",
        {"oid": order_id},
    )
    if not ok:
        return False, "Cancel failed.", 0

    payment_id = int(row["payment_id"]) if pd.notna(row.get("payment_id")) else None
    payment_status = str(row["pay_status"]).lower() if pd.notna(row.get("pay_status")) else ""
    payment_method = str(row["method"]).lower() if pd.notna(row.get("method")) else ""
    refund_amount = 0.0

    # Mark any active delivery as failed so the courier can be released immediately.
    execute(
        """
        UPDATE Delivery
        SET status = 'failed'
        WHERE order_id = :oid
          AND status IN ('assigned', 'picked_up')
        """,
        {"oid": order_id},
    )
    execute(
        """
        UPDATE Courier c
        JOIN Delivery d ON d.courier_id = c.courier_id
        SET c.is_available = 1
        WHERE d.order_id = :oid
          AND NOT EXISTS (
              SELECT 1
              FROM Delivery d2
              WHERE d2.courier_id = c.courier_id
                AND d2.status IN ('assigned', 'picked_up')
          )
        """,
        {"oid": order_id},
    )

    if payment_id is not None:
        if payment_method == "cash" and payment_status == "pending":
            execute(
                "UPDATE Payment SET status='failed' WHERE payment_id=:pid AND status='pending'",
                {"pid": payment_id},
            )
        elif payment_status == "completed":
            existing_refund = scalar(
                "SELECT refund_id FROM Refund WHERE payment_id = :pid LIMIT 1",
                {"pid": payment_id},
            )
            if not existing_refund:
                refund_amount = float(row["total_amount"] or 0)
                execute(
                    """
                    INSERT INTO Refund (payment_id, amount, reason, status, initiated_by)
                    VALUES (:pid, :amt, :reason, 'pending', :uid)
                    """,
                    {
                        "pid": payment_id,
                        "amt": refund_amount,
                        "reason": str(reason or "Cancelled")[:1000],
                        "uid": int(user_id),
                    },
                )
            else:
                refund_row = query(
                    "SELECT amount FROM Refund WHERE refund_id = :rid LIMIT 1",
                    {"rid": int(existing_refund)},
                )
                if not refund_row.empty:
                    refund_amount = float(refund_row.iloc[0]["amount"] or 0)

    if revenue_ledger_available():
        _ensure_order_reversal_entry(order_id)

    log_audit_event(
        user_id,
        "order_cancelled",
        "Order",
        order_id,
        {"reason": reason, "refund_amount": refund_amount},
    )
    return True, "Cancelled.", refund_amount


# ── Inventory / PO helpers ─────────────────────────────────────────────────

def auto_receive_purchase_orders(target_branch_id: int = None):
    params = {"delay": PO_AUTO_RECEIVE_MINUTES}
    bf = ""
    if target_branch_id:
        bf = " AND po.branch_id = :branch_id "
        params["branch_id"] = target_branch_id

    pending_pos = query(
        "SELECT po.po_id, po.branch_id, po.total_cost FROM Purchase_Order po "
        "WHERE po.status = 'sent' AND po.received_at IS NULL "
        f"AND TIMESTAMPDIFF(MINUTE, po.ordered_at, NOW()) >= :delay {bf}",
        params,
    )
    if pending_pos.empty:
        return

    for _, po_row in pending_pos.iterrows():
        po_id    = int(po_row["po_id"])
        branch   = int(po_row["branch_id"])
        cost     = float(po_row["total_cost"])
        execute("UPDATE Purchase_Order_Item SET quantity_received=quantity_ordered WHERE po_id=:po_id", {"po_id": po_id})
        try:
            call_procedure("sp_receive_purchase_order", [po_id])
            execute(
                "UPDATE Inventory SET alert_triggered=0, alert_resolved=1, alert_resolved_at=NOW() "
                "WHERE branch_id=:bid AND alert_triggered=1 AND alert_resolved=0 AND quantity_on_hand > reorder_level",
                {"bid": branch},
            )
            log_audit_event(0, "po_auto_received", "Purchase_Order", po_id, {"branch_id": branch, "total_cost": cost})
        except Exception as e:
            logger.error("[PO SYNC ERROR] PO #%s: %s", po_id, e)


def record_purchase_order_expense(po_id: int, branch_id: int, total_cost: float) -> bool:
    if not revenue_ledger_available():
        return True
    dup = scalar(
        "SELECT COUNT(*) FROM Revenue WHERE txn_type='po_expense' AND reference_type='PO' AND reference_id=:pid",
        {"pid": int(po_id)},
    )
    if int(dup or 0) > 0:
        return True
    return execute(
        "INSERT INTO Revenue (branch_id, txn_type, reference_id, reference_type, amount, description) "
        "VALUES (:bid, 'po_expense', :pid, 'PO', :amt, CONCAT('PO #', :pid, ' — purchase'))",
        {"bid": int(branch_id), "pid": int(po_id), "amt": abs(float(total_cost))},
    )


# ── Feedback ───────────────────────────────────────────────────────────────

def get_feedback_by_order(order_id: int):
    return query(
        "SELECT * FROM Feedback WHERE order_id=:oid LIMIT 1", {"oid": order_id}
    )


def submit_feedback(order_id: int, customer_id: int, food_rating: int, delivery_rating: int, comment: str = "") -> bool:
    if not (1 <= food_rating <= 5 and 1 <= delivery_rating <= 5):
        return False
    existing = get_feedback_by_order(order_id)
    if not existing.empty:
        ok = execute(
            "UPDATE Feedback SET food_rating=:fr, delivery_rating=:dr, comment=:c, submitted_at=NOW() WHERE order_id=:oid",
            {"fr": food_rating, "dr": delivery_rating, "c": comment.strip(), "oid": order_id},
        )
        if ok:
            _refresh_courier_rating_for_order(order_id)
        return ok
    ok = execute(
        "INSERT INTO Feedback (order_id, customer_id, food_rating, delivery_rating, comment) VALUES (:oid,:cid,:fr,:dr,:c)",
        {"oid": order_id, "cid": customer_id, "fr": food_rating, "dr": delivery_rating, "c": comment.strip()},
    )
    if ok:
        _refresh_courier_rating_for_order(order_id)
    return ok


def _refresh_courier_rating_for_order(order_id: int):
    cid = scalar("SELECT courier_id FROM Delivery WHERE order_id=:oid LIMIT 1", {"oid": order_id})
    if not cid:
        return False
    return _refresh_courier_rating(int(cid))


def _refresh_courier_rating(courier_id: int) -> bool:
    avg = scalar(
        "SELECT ROUND(AVG(f.delivery_rating),2) FROM Delivery d JOIN Feedback f ON f.order_id=d.order_id WHERE d.courier_id=:cid",
        {"cid": int(courier_id)},
    )
    return execute(
        "UPDATE Courier SET rating=:r WHERE courier_id=:cid",
        {"r": float(avg or 0), "cid": int(courier_id)},
    )


# ── Reconciliation & sync ──────────────────────────────────────────────────

def reconcile_order_consistency(branch_id: int = None):
    bf_sql = "" if not branch_id else f" AND o.branch_id = {int(branch_id)}"
    rows = query(
        "SELECT o.order_id, o.status FROM `Order` o WHERE 1=1" + bf_sql
    )
    if rows.empty:
        return
    for _, row in rows.iterrows():
        order_id = int(row["order_id"])
        status   = str(row["status"])
        if status != "cancelled":
            _ensure_order_revenue_entry(order_id)
        else:
            _ensure_order_reversal_entry(order_id)


def _ensure_order_revenue_entry(order_id: int):
    if not revenue_ledger_available():
        return
    existing = scalar(
        "SELECT COUNT(*) FROM Revenue WHERE txn_type='order_revenue' AND reference_type='Order' AND reference_id=:oid",
        {"oid": order_id},
    )
    if int(existing or 0) > 0:
        return
    order = query("SELECT branch_id, total_amount FROM `Order` WHERE order_id=:oid", {"oid": order_id})
    if order.empty:
        return
    execute(
        "INSERT INTO Revenue (branch_id, txn_type, reference_id, reference_type, amount, description) "
        "VALUES (:bid, 'order_revenue', :oid, 'Order', :amt, CONCAT('Order #', :oid, ' placed'))",
        {"bid": int(order.iloc[0]["branch_id"]), "oid": order_id, "amt": float(order.iloc[0]["total_amount"])},
    )


def _ensure_order_reversal_entry(order_id: int):
    if not revenue_ledger_available():
        return
    existing = scalar(
        "SELECT COUNT(*) FROM Revenue WHERE txn_type='adjustment' AND reference_type='OrderReversal' AND reference_id=:oid",
        {"oid": order_id},
    )
    if int(existing or 0) > 0:
        return
    rev = query(
        "SELECT branch_id, amount FROM Revenue WHERE txn_type='order_revenue' AND reference_type='Order' AND reference_id=:oid ORDER BY created_at DESC LIMIT 1",
        {"oid": order_id},
    )
    if rev.empty:
        return
    execute(
        "INSERT INTO Revenue (branch_id, txn_type, reference_id, reference_type, amount, description) "
        "VALUES (:bid, 'adjustment', :oid, 'OrderReversal', :amt, CONCAT('Order #', :oid, ' revenue reversed'))",
        {"bid": int(rev.iloc[0]["branch_id"]), "oid": order_id, "amt": -abs(float(rev.iloc[0]["amount"]))},
    )


def _get_max_prep_time(order_id: int) -> int:
    """Get max prep time in minutes for order items."""
    r = query("""
        SELECT MAX(mi.prep_time_min) as max_prep
        FROM Order_Item oi
        JOIN Menu_Item mi ON oi.item_id = mi.item_id
        WHERE oi.order_id = :oid
    """, {"oid": order_id})
    if r.empty or r.iloc[0]["max_prep"] is None:
        return 15
    return int(r.iloc[0]["max_prep"])


def _is_fifo_assigned(order_id: int) -> bool:
    """Check if order is in a FIFO batch assignment."""
    try:
        d = query("SELECT delivery_id FROM Delivery WHERE order_id = :oid", {"oid": order_id})
        return not d.empty
    except:
        return False


def auto_confirm_pending_orders(target_branch_id: int = None):
    """pending -> confirmed after 30 seconds."""
    bf = "" if not target_branch_id else f" AND branch_id = {int(target_branch_id)}"
    pending = query(
        "SELECT order_id, placed_at FROM `Order` WHERE status = 'pending'" + bf
    )
    if pending.empty:
        return
    now = pd.Timestamp.now()
    for _, row in pending.iterrows():
        order_id = int(row["order_id"])
        placed_at = pd.to_datetime(row["placed_at"])
        elapsed = (now - placed_at).total_seconds()
        if elapsed >= 30:
            call_procedure("sp_update_order_status", [order_id, "confirmed", 0])


def auto_start_preparing(target_branch_id: int = None):
    """confirmed -> preparing after 2 minutes."""
    bf = "" if not target_branch_id else f" AND branch_id = {int(target_branch_id)}"
    confirmed = query(
        "SELECT order_id, updated_at FROM `Order` WHERE status = 'confirmed'" + bf
    )
    if confirmed.empty:
        return
    now = pd.Timestamp.now()
    for _, row in confirmed.iterrows():
        order_id = int(row["order_id"])
        updated_at = pd.to_datetime(row["updated_at"])
        elapsed = (now - updated_at).total_seconds()
        if elapsed >= 120:
            call_procedure("sp_update_order_status", [order_id, "preparing", 0])


def auto_mark_ready(target_branch_id: int = None):
    """preparing -> ready after max prep time minutes."""
    bf = "" if not target_branch_id else f" AND branch_id = {int(target_branch_id)}"
    preparing = query(
        "SELECT order_id, updated_at FROM `Order` WHERE status = 'preparing'" + bf
    )
    if preparing.empty:
        return
    now = pd.Timestamp.now()
    for _, row in preparing.iterrows():
        order_id = int(row["order_id"])
        updated_at = pd.to_datetime(row["updated_at"])
        max_prep = _get_max_prep_time(order_id)
        elapsed_min = (now - updated_at).total_seconds() / 60
        if elapsed_min >= max_prep:
            call_procedure("sp_update_order_status", [order_id, "ready", 0])


def auto_dispatch_delivery(target_branch_id: int = None):
    """ready -> out_for_delivery after delivery prep time (20min normal, 30min FIFO)."""
    bf = "" if not target_branch_id else f" AND branch_id = {int(target_branch_id)}"
    ready = query(
        "SELECT order_id, updated_at FROM `Order` WHERE status = 'ready'" + bf
    )
    if ready.empty:
        return
    now = pd.Timestamp.now()
    for _, row in ready.iterrows():
        order_id = int(row["order_id"])
        updated_at = pd.to_datetime(row["updated_at"])
        is_fifo = _is_fifo_assigned(order_id)
        wait_min = 30 if is_fifo else 20
        elapsed_min = (now - updated_at).total_seconds() / 60
        if elapsed_min >= wait_min:
            call_procedure("sp_update_order_status", [order_id, "out_for_delivery", 0])


def auto_complete_delivery(target_branch_id: int = None):
    """out_for_delivery -> delivered after 20 minutes."""
    bf = "" if not target_branch_id else f" AND branch_id = {int(target_branch_id)}"
    out_del = query(
        "SELECT order_id, updated_at FROM `Order` WHERE status = 'out_for_delivery'" + bf
    )
    if out_del.empty:
        return
    now = pd.Timestamp.now()
    for _, row in out_del.iterrows():
        order_id = int(row["order_id"])
        updated_at = pd.to_datetime(row["updated_at"])
        elapsed_min = (now - updated_at).total_seconds() / 60
        if elapsed_min >= 20:
            call_procedure("sp_update_order_status", [order_id, "delivered", 0])


def sync_order_automation():
    auto_confirm_pending_orders()
    auto_start_preparing()
    auto_mark_ready()
    auto_dispatch_delivery()
    auto_complete_delivery()
    auto_receive_purchase_orders()
    reconcile_order_consistency()
    trigger_alerts_for_low_stock()
    reconcile_courier_availability()
    apply_staff_schedule_attendance_rules(None)


def run_manual_reconcile(branch_id: int = None):
    reconcile_order_consistency(branch_id=branch_id)
    log_audit_event(0, "manual_reconcile", "System", 0, {"branch_id": branch_id})


def run_manual_fifo_assignment(city: str = None):
    try:
        import courier_assignment as _ca
        _ca.assign_pending_orders_fifo(city=city)
    except Exception as e:
        logger.error("[FIFO ERROR] %s", e)
    log_audit_event(0, "manual_fifo_assignment", "System", 0, {"city": city})


def run_manual_auto_receive(branch_id: int = None):
    auto_receive_purchase_orders(target_branch_id=branch_id)
    log_audit_event(0, "manual_po_auto_receive", "System", 0, {"branch_id": branch_id})
