import os


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


AUTOMATION = {
    "ORDER_FORCE_DELIVER_MINUTES": _int_env("ORDER_FORCE_DELIVER_MINUTES", 45),
    "PO_AUTO_RECEIVE_MINUTES": _int_env("PO_AUTO_RECEIVE_MINUTES", 2),
    "COURIER_MAX_ACTIVE_ORDERS": _int_env("COURIER_MAX_ACTIVE_ORDERS", 4),
}

REFRESH = {
    # Cached read TTL: higher = fewer identical SQL round-trips on Streamlit reruns.
    "LIVE_CACHE_TTL_SECONDS": _int_env("LIVE_CACHE_TTL_SECONDS", 25),
    "DASHBOARD_MS": _int_env("REFRESH_DASHBOARD_MS", 45000),
    "DIAGNOSTICS_MS": _int_env("REFRESH_DIAGNOSTICS_MS", 15000),
    "ORDERS_MS": _int_env("REFRESH_ORDERS_MS", 12000),
    "PAYMENTS_MS": _int_env("REFRESH_PAYMENTS_MS", 12000),
    "TRACKING_MS": _int_env("REFRESH_TRACKING_MS", 8000),
    "FEEDBACK_MS": _int_env("REFRESH_FEEDBACK_MS", 45000),
    "INVENTORY_MS": _int_env("REFRESH_INVENTORY_MS", 45000),
    "COURIERS_MS": _int_env("REFRESH_COURIERS_MS", 20000),
    "PORTAL_MS": _int_env("REFRESH_PORTAL_MS", 10000),
}

FEATURE_FLAGS = {
    "ENABLE_POWER_BI_EMBED": os.getenv("ENABLE_POWER_BI_EMBED", "1").strip() == "1",
    "ENABLE_WORKER_LOOP": os.getenv("ENABLE_WORKER_LOOP", "0").strip() == "1",
}

SECURITY = {
    "STAFF_SESSION_TIMEOUT_HOURS": _int_env("STAFF_SESSION_TIMEOUT_HOURS", 8),
    "LOGIN_MAX_ATTEMPTS_PER_WINDOW": _int_env("LOGIN_MAX_ATTEMPTS_PER_WINDOW", 12),
    "LOGIN_RATE_WINDOW_SECONDS": _int_env("LOGIN_RATE_WINDOW_SECONDS", 300),
}

WORKER = {
    "SLEEP_SECONDS": _int_env("WORKER_SLEEP_SECONDS", 5),
    "LOCK_NAME": os.getenv("WORKER_LOCK_NAME", "ghost_kitchen_worker"),
    "SNAPSHOT_HOUR_24": _int_env("SNAPSHOT_HOUR_24", 2),
    "SNAPSHOT_DIR": os.getenv("SNAPSHOT_DIR", "snapshots"),
}
