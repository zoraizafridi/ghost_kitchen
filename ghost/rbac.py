"""
rbac.py  —  Role-Based Access Control utilities for Ghost Kitchen
Each helper returns SQL fragment + params dict that callers inject into queries.
This guarantees every portal query is automatically scoped to the correct branch/city.
"""

from __future__ import annotations
from typing import Optional, Tuple


# ---------------------------------------------------------------------------
# Role capabilities
# ---------------------------------------------------------------------------

ROLE_CAPS = {
    "admin": {
        "can_hire_fire":    True,
        "can_view_all_revenue": True,
        "can_view_all_branches": True,
        "can_manage_users": True,
        "can_manage_promos": True,
        "scope": "system",
    },
    "manager": {
        "can_hire_fire":    False,
        "can_view_all_revenue": False,
        "can_view_all_branches": False,
        "can_manage_users": False,
        "can_manage_promos": True,
        "scope": "branch",
    },
    "kitchen_staff": {
        "scope": "branch",
    },
    "cashier": {
        "scope": "branch",
    },
    "courier": {
        "scope": "city",
    },
}


def can(role: str, capability: str) -> bool:
    return bool(ROLE_CAPS.get(role, {}).get(capability, False))


def get_scope(role: str) -> str:
    return ROLE_CAPS.get(role, {}).get("scope", "branch")


# ---------------------------------------------------------------------------
# SQL scope builders
# ---------------------------------------------------------------------------

def branch_filter(
    role: str,
    branch_id: Optional[int],
    table_alias: str = "o",
    col: str = "branch_id",
) -> Tuple[str, dict]:
    """
    Returns (sql_fragment, params).
    Admin → no filter (1=1).
    Others → table_alias.col = :_rbac_branch_id
    """
    if role == "admin" or branch_id is None:
        return "1=1", {}
    return f"{table_alias}.{col} = :_rbac_branch_id", {"_rbac_branch_id": int(branch_id)}


def city_filter(
    role: str,
    city: Optional[str],
    table_alias: str = "z",
    col: str = "city",
) -> Tuple[str, dict]:
    """City-level filter used for courier portal."""
    if role == "admin" or not city:
        return "1=1", {}
    return f"{table_alias}.{col} = :_rbac_city", {"_rbac_city": city}


def revenue_branch_filter(role: str, branch_id: Optional[int]) -> Tuple[str, dict]:
    """Scopes Revenue ledger queries."""
    if role == "admin":
        return "1=1", {}
    if branch_id is None:
        return "1=0", {}   # manager with no branch sees nothing
    return "r.branch_id = :_rbac_branch_id", {"_rbac_branch_id": int(branch_id)}


def order_branch_filter(role: str, branch_id: Optional[int]) -> Tuple[str, dict]:
    if role == "admin":
        return "1=1", {}
    if branch_id is None:
        return "1=0", {}
    return "o.branch_id = :_rbac_branch_id", {"_rbac_branch_id": int(branch_id)}


def inventory_branch_filter(role: str, branch_id: Optional[int]) -> Tuple[str, dict]:
    if role == "admin":
        return "1=1", {}
    if branch_id is None:
        return "1=0", {}
    return "inv.branch_id = :_rbac_branch_id", {"_rbac_branch_id": int(branch_id)}


def po_branch_filter(role: str, branch_id: Optional[int]) -> Tuple[str, dict]:
    if role == "admin":
        return "1=1", {}
    if branch_id is None:
        return "1=0", {}
    return "po.branch_id = :_rbac_branch_id", {"_rbac_branch_id": int(branch_id)}


def payment_branch_filter(role: str, branch_id: Optional[int]) -> Tuple[str, dict]:
    if role == "admin":
        return "1=1", {}
    if branch_id is None:
        return "1=0", {}
    return "o.branch_id = :_rbac_branch_id", {"_rbac_branch_id": int(branch_id)}


def menu_branch_filter(role: str, branch_id: Optional[int]) -> Tuple[str, dict]:
    if role == "admin":
        return "1=1", {}
    if branch_id is None:
        return "1=0", {}
    return "m.branch_id = :_rbac_branch_id", {"_rbac_branch_id": int(branch_id)}


def courier_city_filter(city: Optional[str]) -> Tuple[str, dict]:
    """Filter couriers and deliveries by city."""
    if not city:
        return "1=1", {}
    return (
        """
        EXISTS (
            SELECT 1 FROM Courier_Zone cz2
            JOIN Zone z2 ON cz2.zone_id = z2.zone_id
            WHERE cz2.courier_id = c.courier_id
              AND z2.city = :_rbac_city
        )
        """,
        {"_rbac_city": city},
    )