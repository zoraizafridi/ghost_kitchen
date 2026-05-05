import os
import sys
from datetime import datetime, timedelta

import streamlit as st
from streamlit_autorefresh import st_autorefresh

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import charts
import database as db
from auth_manager import require_auth
from config import REFRESH
from styles import inject_css
from ui_helpers import section_title, subtle_caption


auth_name, role, branch_id, _auth_uid = require_auth()
inject_css()

if role not in ("admin", "manager"):
    st.warning("You do not have permission to view customer feedback.")
    st.stop()

if role == "manager" and not branch_id:
    st.error("Manager account is not mapped to a branch.")
    st.stop()

st_autorefresh(interval=REFRESH["FEEDBACK_MS"], key="feedback_autorefresh")
subtle_caption(f"Customer feedback live view · {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

branches = db.get_branches()

f1, f2, f3 = st.columns(3)

branch_filter_id = branch_id if role == "manager" else None
with f1:
    if role == "admin" and not branches.empty:
        branch_map = {"All branches": None}
        branch_map.update({str(row["name"]): int(row["branch_id"]) for _, row in branches.iterrows()})
        selected_branch = st.selectbox("Branch", list(branch_map.keys()))
        branch_filter_id = branch_map[selected_branch]
    else:
        manager_branch_name = "Assigned branch"
        if role == "manager" and not branches.empty:
            match = branches[branches["branch_id"] == branch_id]
            if not match.empty:
                manager_branch_name = str(match.iloc[0]["name"])
        st.text_input("Branch", value=manager_branch_name, disabled=True)

with f2:
    focus_mode = st.selectbox("Focus", ["All reviews", "Commented only", "Needs attention"])

with f3:
    window_label = st.selectbox("Window", ["All time", "Last 7 days", "Last 30 days", "Last 90 days"], index=2)

filters = ["1=1"]
params = {}

if branch_filter_id:
    filters.append("o.branch_id = :branch_id")
    params["branch_id"] = branch_filter_id

window_days = {"Last 7 days": 7, "Last 30 days": 30, "Last 90 days": 90}.get(window_label)
if window_days:
    filters.append("f.submitted_at >= :window_start")
    params["window_start"] = datetime.now() - timedelta(days=window_days)

if focus_mode == "Commented only":
    filters.append("COALESCE(NULLIF(TRIM(f.comment), ''), '') <> ''")
elif focus_mode == "Needs attention":
    filters.append("(f.food_rating <= 2 OR f.delivery_rating <= 2)")

where_sql = " AND ".join(filters)

summary_df = db.query(
    f"""
    SELECT COUNT(*) AS total_reviews,
           ROUND(AVG((f.food_rating + f.delivery_rating) / 2), 2) AS overall_avg,
           ROUND(AVG(f.food_rating), 2) AS food_avg,
           ROUND(AVG(f.delivery_rating), 2) AS delivery_avg,
           SUM(CASE WHEN f.food_rating <= 2 OR f.delivery_rating <= 2 THEN 1 ELSE 0 END) AS attention_reviews
    FROM Feedback f
    JOIN `Order` o ON o.order_id = f.order_id
    WHERE {where_sql}
    """,
    params,
)

summary = summary_df.iloc[0] if not summary_df.empty else {}
total_reviews = int(summary["total_reviews"]) if summary_df is not None and not summary_df.empty and summary["total_reviews"] is not None else 0
overall_avg = float(summary["overall_avg"]) if total_reviews and summary["overall_avg"] is not None else 0.0
food_avg = float(summary["food_avg"]) if total_reviews and summary["food_avg"] is not None else 0.0
delivery_avg = float(summary["delivery_avg"]) if total_reviews and summary["delivery_avg"] is not None else 0.0
attention_reviews = int(summary["attention_reviews"]) if total_reviews and summary["attention_reviews"] is not None else 0

section_title("Feedback Overview")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Reviews", f"{total_reviews:,}")
m2.metric("Overall Avg", f"{overall_avg:.2f} / 5" if total_reviews else "0 / 5")
m3.metric("Food Avg", f"{food_avg:.2f} / 5" if total_reviews else "0 / 5")
m4.metric("Needs Attention", f"{attention_reviews:,}")

if total_reviews == 0:
    st.info("No customer feedback matches the current filters yet.")
    st.stop()

branch_df = db.query(
    f"""
    SELECT br.name AS branch,
           COUNT(*) AS reviews,
           ROUND(AVG((f.food_rating + f.delivery_rating) / 2), 2) AS overall_avg,
           ROUND(AVG(f.food_rating), 2) AS food_avg,
           ROUND(AVG(f.delivery_rating), 2) AS delivery_avg,
           MAX(f.submitted_at) AS latest_review
    FROM Feedback f
    JOIN `Order` o ON o.order_id = f.order_id
    JOIN Branch br ON br.branch_id = o.branch_id
    WHERE {where_sql}
    GROUP BY br.branch_id, br.name
    ORDER BY overall_avg DESC, reviews DESC, br.name ASC
    """,
    params,
)

section_title("Branch Breakdown")
if not branch_df.empty:
    chart_df = branch_df.copy()
    st.plotly_chart(
        charts.bar(chart_df, x="branch", y="overall_avg", title="Average Rating by Branch", color="#10B981"),
        use_container_width=True,
    )
    st.dataframe(
        branch_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "branch": "Branch",
            "reviews": st.column_config.NumberColumn("Reviews", format="%d"),
            "overall_avg": st.column_config.NumberColumn("Overall Avg", format="%.2f"),
            "food_avg": st.column_config.NumberColumn("Food Avg", format="%.2f"),
            "delivery_avg": st.column_config.NumberColumn("Delivery Avg", format="%.2f"),
            "latest_review": st.column_config.DatetimeColumn("Latest Review", format="D MMM YYYY, h:mm a"),
        },
    )
else:
    st.info("No branch-level feedback data is available for the current filters.")

attention_df = db.query(
    f"""
    SELECT f.feedback_id, f.order_id, c.full_name AS customer, br.name AS branch,
           COALESCE(u.full_name, 'Unassigned') AS courier,
           f.food_rating, f.delivery_rating,
           ROUND((f.food_rating + f.delivery_rating) / 2, 1) AS overall_rating,
           f.comment, f.submitted_at
    FROM Feedback f
    JOIN `Order` o ON o.order_id = f.order_id
    JOIN Customer c ON c.customer_id = f.customer_id
    JOIN Branch br ON br.branch_id = o.branch_id
    LEFT JOIN Delivery d ON d.order_id = o.order_id
    LEFT JOIN Courier cr ON cr.courier_id = d.courier_id
    LEFT JOIN User u ON u.user_id = cr.user_id
    WHERE {where_sql}
      AND (f.food_rating <= 2 OR f.delivery_rating <= 2)
    ORDER BY f.submitted_at DESC
    LIMIT 25
    """,
    params,
)

section_title("Attention Queue")
if attention_df.empty:
    st.success("No low-rated reviews need attention right now.")
else:
    st.dataframe(
        attention_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "feedback_id": st.column_config.NumberColumn("Feedback #", format="%d"),
            "order_id": st.column_config.NumberColumn("Order #", format="%d"),
            "customer": "Customer",
            "branch": "Branch",
            "courier": "Courier",
            "food_rating": st.column_config.NumberColumn("Food", format="%d"),
            "delivery_rating": st.column_config.NumberColumn("Delivery", format="%d"),
            "overall_rating": st.column_config.NumberColumn("Overall", format="%.1f"),
            "comment": "Comment",
            "submitted_at": st.column_config.DatetimeColumn("Submitted", format="D MMM YYYY, h:mm a"),
        },
    )

feedback_df = db.query(
    f"""
    SELECT f.feedback_id, f.order_id, c.full_name AS customer, br.name AS branch,
           COALESCE(u.full_name, 'Unassigned') AS courier,
           f.food_rating, f.delivery_rating,
           ROUND((f.food_rating + f.delivery_rating) / 2, 1) AS overall_rating,
           f.comment, f.submitted_at
    FROM Feedback f
    JOIN `Order` o ON o.order_id = f.order_id
    JOIN Customer c ON c.customer_id = f.customer_id
    JOIN Branch br ON br.branch_id = o.branch_id
    LEFT JOIN Delivery d ON d.order_id = o.order_id
    LEFT JOIN Courier cr ON cr.courier_id = d.courier_id
    LEFT JOIN User u ON u.user_id = cr.user_id
    WHERE {where_sql}
    ORDER BY f.submitted_at DESC
    LIMIT 200
    """,
    params,
)

section_title("Recent Reviews")
st.download_button(
    "Download Feedback CSV",
    data=feedback_df.to_csv(index=False).encode("utf-8"),
    file_name="customer_feedback.csv",
    mime="text/csv",
    use_container_width=False,
)
st.dataframe(
    feedback_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "feedback_id": st.column_config.NumberColumn("Feedback #", format="%d"),
        "order_id": st.column_config.NumberColumn("Order #", format="%d"),
        "customer": "Customer",
        "branch": "Branch",
        "courier": "Courier",
        "food_rating": st.column_config.NumberColumn("Food", format="%d"),
        "delivery_rating": st.column_config.NumberColumn("Delivery", format="%d"),
        "overall_rating": st.column_config.NumberColumn("Overall", format="%.1f"),
        "comment": "Comment",
        "submitted_at": st.column_config.DatetimeColumn("Submitted", format="D MMM YYYY, h:mm a"),
    },
)
