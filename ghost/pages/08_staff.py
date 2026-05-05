import streamlit as st
import pandas as pd
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from styles import status_badge, section_header

from auth_manager import require_auth, validate_staff_password_policy
from rbac import can
import bcrypt
from ui_helpers import db_error
auth_name, role, branch_id, auth_user_id = require_auth()
db.apply_staff_schedule_attendance_rules(int(auth_user_id) if auth_user_id is not None else None)
CAN_HIRE_FIRE = can(role, "can_hire_fire")


def _mask_email(email: str) -> str:
    text = str(email or "")
    if "@" not in text:
        return text
    name, domain = text.split("@", 1)
    if len(name) <= 1:
        return f"* @{domain}"
    if len(name) == 2:
        return f"{name[0]}* @{domain}".replace(" ", "")
    return f"{name[0]}{'*' * (len(name) - 2)}{name[-1]}@{domain}"

if role not in ("admin", "manager"):
    st.warning("You don't have permission to view this page.")
    st.stop()

if role == "manager" and not branch_id:
    st.error("Manager account is not mapped to any branch. Please contact an administrator.")
    st.stop()





if role == "admin":
    tab1, tab2 = st.tabs(["Schedules", "Staff List"])
else:
    tab1, tab2 = st.tabs(["Schedules", "Staff List"])


with tab1:
    f1, f2 = st.columns(2)
    with f1:
        
        if role == "admin":
            branches = db.query("SELECT branch_id, name FROM Branch ORDER BY name")
            bmap = {"All": None}
            if not branches.empty:
                for _, branch_row in branches.iterrows():
                    label = f"{branch_row['name']} (ID:{int(branch_row['branch_id'])})"
                    bmap[label] = int(branch_row["branch_id"])
            sel_branch = st.selectbox("Branch", list(bmap.keys()))
        else:
            
            bmap = {None: branch_id}
            sel_branch = None
            if branch_id:
                br_name = db.query("SELECT name FROM Branch WHERE branch_id = :bid", {"bid": branch_id})
                if not br_name.empty:
                    st.info(f"Showing schedules for: **{br_name.iloc[0]['name']}**")

    with f2:
        status_opts = ["All","scheduled","completed","absent"]
        sel_status = st.selectbox("Shift Status", status_opts)

    where_clauses = ["1=1"]
    params = {}
    if role == "manager":
        where_clauses.append("ss.branch_id = :branch_id")
        params["branch_id"] = branch_id
    elif role == "admin" and bmap.get(sel_branch):
        where_clauses.append("ss.branch_id = :branch_id")
        params["branch_id"] = bmap[sel_branch]
    if sel_status != "All":
        where_clauses.append("ss.status = :status")
        params["status"] = sel_status

    schedules_out = db.query_ex(f"""
        SELECT ss.assignment_id, u.full_name AS staff, br.name AS branch,
               ss.shift_name, ss.date, ss.start_time, ss.end_time,
               ss.status, ss.notes
        FROM Staff_Schedule ss
        JOIN User u ON ss.user_id = u.user_id
        JOIN Branch br ON ss.branch_id = br.branch_id
        WHERE {db.build_where_clause(where_clauses)}
        ORDER BY ss.date DESC, ss.start_time
    """, params)
    if not schedules_out.ok:
        db_error("Could not load schedules (database error).", schedules_out.error or "", stop=True)
    schedules = schedules_out.dataframe

    if schedules.empty:
        if role == "admin" and sel_branch != "All":
            st.info("No schedules for this branch. Select **All** in the branch filter to view every location.")
        else:
            st.info("No schedules match the current filters. Add shifts below or widen the branch filter.")
    else:
        display = schedules.copy()
        display["date"] = pd.to_datetime(display["date"]).dt.date
        
        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True,
            column_order=["assignment_id", "staff", "branch", "shift_name", "date", "start_time", "end_time", "status", "notes"],
            column_config={
                "assignment_id": st.column_config.NumberColumn("#", format="%d"),
                "staff": "Staff",
                "branch": "Branch",
                "shift_name": "Shift",
                "date": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
                "start_time": "Start",
                "end_time": "End",
                "status": st.column_config.TextColumn("Status"),
                "notes": "Notes"
            }
        )


with tab2:
    st.subheader("Active Staff Members")
    
    
    staff_query = """
        SELECT 
            u.user_id,
            u.full_name,
            u.email,
            u.phone,
            u.is_active,
            COALESCE(br.name, 'Unassigned') as branch,
            GROUP_CONCAT(r.name ORDER BY r.name SEPARATOR ', ') as roles
        FROM User u
        LEFT JOIN Branch br ON u.branch_id = br.branch_id
        LEFT JOIN User_Role_Map urm ON u.user_id = urm.user_id
        LEFT JOIN Role r ON urm.role_id = r.role_id
        WHERE urm.role_id IS NOT NULL AND u.is_active = 1
    """
    staff_params = {}
    if role == "manager":
        staff_query += " AND u.branch_id = :branch_id "
        staff_params["branch_id"] = branch_id
    staff_query += " GROUP BY u.user_id ORDER BY u.full_name "
    
    staff_df = db.query(staff_query, staff_params)
    
    st.metric("Total Active Staff", len(staff_df))
    st.markdown("<br>", unsafe_allow_html=True)
    
    if staff_df.empty:
        st.error("No staff data found")
    else:
        
        display_df = staff_df.copy()
        if role != "admin":
            display_df["email"] = display_df["email"].apply(_mask_email)
        display_df["Status"] = display_df["is_active"].apply(lambda x: "Active" if x else "Inactive")
        display_df = display_df[["user_id", "full_name", "email", "phone", "branch", "roles", "Status"]]
        display_df.columns = ["ID", "Name", "Email", "Phone", "Branch", "Roles", "Status"]
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        if role == "admin":
            st.download_button(
                "Download Staff Emails CSV",
                data=staff_df[["full_name", "email", "phone", "branch", "roles"]].to_csv(index=False).encode("utf-8"),
                file_name="staff_contacts_admin.csv",
                mime="text/csv",
                use_container_width=True,
            )
        
        
        st.markdown("---")
        st.subheader("Staff by Role")
        
        role_stats = {}
        for _, row in staff_df.iterrows():
            roles = str(row['roles']).split(', ') if row['roles'] else []
            for r in roles:
                if r not in role_stats:
                    role_stats[r] = []
                role_stats[r].append(row)
        
        role_icons = {
            "admin": "[Admin]",
            "manager": "[Manager]",
            "kitchen_staff": "[Kitchen]",
            "cashier": "[Cashier]",
            "courier": "[Courier]",
        }
        
        for staff_role in sorted(role_stats.keys()):
            staff_count = len(role_stats[staff_role])
            icon = role_icons.get(staff_role, "[Staff]")
            
            with st.expander(f"{icon} {staff_role.upper()} ({staff_count})"):
                role_data = []
                for staff in role_stats[staff_role]:
                    role_data.append({
                        "ID": staff["user_id"],
                        "Name": staff["full_name"],
                        "Email": staff["email"],
                        "Phone": staff["phone"],
                        "Branch": staff["branch"],
                        "Active": "Active" if staff["is_active"] else "Inactive",
                    })
                st.dataframe(pd.DataFrame(role_data), use_container_width=True, hide_index=True)

    
    if CAN_HIRE_FIRE:
        st.markdown("<br><br>", unsafe_allow_html=True)
        t1, t2, t3, t4 = st.tabs(
            ["Hire Staff Member", "Fire Staff Member", "Reset Password", "Reset All Staff Passwords"]
        )

        with t1:
            section_header("Hire New Staff Member")
            with st.form("hire_staff_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    new_name = st.text_input("Full Name")
                    new_email = st.text_input("Email")
                    new_phone = st.text_input("Phone")
                    new_password = st.text_input(
                        "Temporary Password",
                        type="password",
                        help="At least 8 chars, with upper/lowercase letters and a number.",
                    )
                with c2:
                    
                    roles_df = db.query("SELECT role_id, name FROM Role")
                    role_map = dict(zip(roles_df["name"], roles_df["role_id"]))
                    new_role = st.selectbox(
                        "Assign Role",
                        list(role_map.keys()),
                        index=list(role_map.keys()).index("courier") if "courier" in role_map else 0,
                    )
                    st.caption("Choose the role first, then assign the branch where this staff member will work.")
                    
                    
                    branches_df = db.query("SELECT branch_id, name FROM Branch ORDER BY name")
                    branch_options = []
                    if branches_df.empty:
                        st.warning("No branches found. Create a branch before hiring staff.")
                    else:
                        branch_options = [
                            {
                                "label": f"{row['name']} (ID:{int(row['branch_id'])})",
                                "branch_id": int(row["branch_id"]),
                                "branch_name": str(row["name"]),
                            }
                            for _, row in branches_df.iterrows()
                        ]
                        if role == "manager":
                            if branch_id is None:
                                branch_options = []
                            else:
                                branch_options = [
                                    option for option in branch_options
                                    if int(option["branch_id"]) == int(branch_id)
                                ]
                            if not branch_options:
                                st.warning("Your manager account has no matching branch row to assign.")
                    
                    branch_labels = [option["label"] for option in branch_options]
                    new_branch = (
                        st.selectbox(
                            "Assign Branch",
                            branch_labels,
                            disabled=len(branch_labels) == 0,
                            help="Required. The new staff account will be linked to this branch during hiring.",
                        )
                        if branch_labels
                        else None
                    )
                    selected_branch = next(
                        (option for option in branch_options if option["label"] == new_branch),
                        None,
                    )
                    if selected_branch:
                        st.caption(
                            f"New hire will be assigned to branch: **{selected_branch['branch_name']}**"
                        )
                
                hire_btn = st.form_submit_button("Hire Staff Member", type="primary")
                
                if hire_btn:
                    if not new_name or not new_email or not new_phone or not new_password:
                        st.error("Please fill all fields.")
                    elif not branch_labels or selected_branch is None:
                        st.error("Select a branch. If the list is empty, add branches first.")
                    else:
                        ok_pw, pw_msg = validate_staff_password_policy(new_password)
                        if not ok_pw:
                            st.error(pw_msg)
                        else:
                            password_hash = bcrypt.hashpw(
                                new_password.encode("utf-8"),
                                bcrypt.gensalt(),
                            ).decode("utf-8")
                            bid = int(selected_branch["branch_id"])
                            branch_name = str(selected_branch["branch_name"])
                            actor = int(auth_user_id) if auth_user_id is not None else 0
                            user_id = db.execute_get_id(
                                """
                                INSERT INTO User (full_name, email, phone, password_hash, branch_id, is_active)
                                VALUES (:name, :email, :phone, :password_hash, :bid, 1)
                                """,
                                {
                                    "name": new_name.strip(),
                                    "email": new_email.strip().lower(),
                                    "phone": new_phone.strip(),
                                    "password_hash": password_hash,
                                    "bid": bid,
                                }
                            )
                        
                            if user_id:
                            
                                db.execute(
                                    "INSERT INTO User_Role_Map (user_id, role_id) VALUES (:uid, :rid)",
                                    {"uid": int(user_id), "rid": int(role_map[new_role])}
                                )
                            
                            
                                if new_role == "courier":
                                    db.execute(
                                        """
                                        INSERT INTO Courier (user_id, vehicle_type, license_plate, is_available)
                                        VALUES (:uid, 'bicycle', :plate, 1)
                                        """,
                                        {"uid": int(user_id), "plate": f"HIRE-{user_id}"}
                                    )
                                db.log_audit_event(
                                    actor_user_id=actor,
                                    event_type="staff_hired",
                                    entity_type="User",
                                    entity_id=int(user_id),
                                    details_json={
                                        "name": new_name,
                                        "role": new_role,
                                        "branch_id": bid,
                                        "branch_name": branch_name,
                                    },
                                )
                            
                                st.success(
                                    f"Successfully hired {new_name} as {new_role} and assigned them to {branch_name}."
                                )
                                st.rerun()
                            else:
                                st.error(
                                    "Could not create the user. The email or phone may already exist, "
                                    "or a database constraint failed. Pick a unique email and phone."
                                )

        with t2:
            section_header("Fire Staff Member")
            st.warning("Firing deactivates an account immediately. Rehire restores access for previously inactive staff.")
            da, db2, dc = st.columns([1,1,1])
            with db2:
                fire_action = st.selectbox("Action", ["Fire (Deactivate)", "Rehire (Reactivate)"])

            with da:
                show_active = "Fire" in fire_action
                staff_pool = db.query("""
                    SELECT u.user_id, u.full_name, r.name as role
                    FROM User u
                    JOIN User_Role_Map urm ON u.user_id = urm.user_id
                    JOIN Role r ON urm.role_id = r.role_id
                    WHERE u.is_active = :is_active
                    AND (:branch_id IS NULL OR u.branch_id = :branch_id)
                ORDER BY u.full_name
                """, {
                    "is_active": 1 if show_active else 0,
                    "branch_id": None,
                })
                staff_map = {f"{r['full_name']} ({r['role']})": r['user_id'] for _, r in staff_pool.iterrows()}
                target_label = "Select Staff to Fire" if show_active else "Select Staff to Rehire"
                target_staff = st.selectbox(target_label, ["Select..."] + list(staff_map.keys()))
            
            with dc:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Execute Action", type="primary"):
                    if target_staff == "Select...":
                        st.error("Please select a staff member.")
                    else:
                        target_id = staff_map[target_staff]
                        val = 0 if "Fire" in fire_action else 1
                        if val == 0 and int(target_id) == int(auth_user_id or 0):
                            st.error("You cannot fire your own admin account.")
                            st.stop()

                        target_role_row = db.query(
                            """
                            SELECT r.name AS role
                            FROM User_Role_Map urm
                            JOIN Role r ON r.role_id = urm.role_id
                            WHERE urm.user_id = :uid
                            ORDER BY r.name
                            LIMIT 1
                            """,
                            {"uid": int(target_id)},
                        )
                        target_role = str(target_role_row.iloc[0]["role"]) if not target_role_row.empty else ""
                        if val == 0 and target_role == "admin":
                            active_admins = db.query(
                                """
                                SELECT COUNT(DISTINCT u.user_id) AS cnt
                                FROM User u
                                JOIN User_Role_Map urm ON urm.user_id = u.user_id
                                JOIN Role r ON r.role_id = urm.role_id
                                WHERE u.is_active = 1 AND r.name = 'admin'
                                """
                            )
                            admin_count = int(active_admins.iloc[0]["cnt"]) if not active_admins.empty else 0
                            if admin_count <= 1:
                                st.error("You cannot fire the last active admin.")
                                st.stop()

                        ok = db.execute(
                            "UPDATE User SET is_active=:v WHERE user_id=:id",
                            {"v": val, "id": int(target_id)},
                        )
                        if ok:
                            db.log_audit_event(
                                actor_user_id=int(auth_user_id) if auth_user_id is not None else 0,
                                event_type="staff_fired" if val == 0 else "staff_rehired",
                                entity_type="User",
                                entity_id=int(target_id),
                                details_json={"action": fire_action, "is_active": val, "role": target_role},
                            )
                            st.success(f"Staff member {target_staff} has been {'fired' if val == 0 else 'rehired'}.")
                            st.rerun()
                        else:
                            st.error("Failed to update staff status.")

        with t3:
            section_header("Reset Staff Password")
            st.caption("Use this for secure temporary reset. Staff should change password at next login.")
            staff_for_reset = db.query(
                """
                SELECT u.user_id, u.full_name, u.email
                FROM User u
                WHERE u.is_active = 1
                  AND (:branch_id IS NULL OR u.branch_id = :branch_id)
                ORDER BY u.full_name
                """,
                {"branch_id": branch_id if role == "manager" else None},
            )
            if staff_for_reset.empty:
                st.info("No active staff available for reset.")
            else:
                reset_map = {
                    f"{r['full_name']} ({r['email']})": int(r["user_id"])
                    for _, r in staff_for_reset.iterrows()
                }
                selected_staff = st.selectbox("Select Staff", list(reset_map.keys()), key="reset_staff_select")
                new_reset_password = st.text_input(
                    "New Temporary Password",
                    type="password",
                    key="reset_password_input",
                )
                if st.button("Reset Password", type="primary", use_container_width=True):
                    ok_pw, pw_msg = validate_staff_password_policy(new_reset_password)
                    if not ok_pw:
                        st.error(pw_msg)
                    else:
                        pw_hash = bcrypt.hashpw(
                            new_reset_password.encode("utf-8"),
                            bcrypt.gensalt(),
                        ).decode("utf-8")
                        target_user_id = reset_map[selected_staff]
                        ok = db.execute(
                            "UPDATE User SET password_hash = :ph WHERE user_id = :uid",
                            {"ph": pw_hash, "uid": target_user_id},
                        )
                        if ok:
                            db.log_audit_event(
                                actor_user_id=int(auth_user_id) if auth_user_id is not None else 0,
                                event_type="staff_password_reset",
                                entity_type="User",
                                entity_id=int(target_user_id),
                                details_json={"reset_by_role": role},
                            )
                            st.success("Password reset successful.")
                        else:
                            st.error("Password reset failed.")

        with t4:
            section_header("Reset All Active Staff Passwords")
            st.warning(
                "This sets all active non-admin staff passwords to the default value "
                "`password`. Use only for lab/demo reset."
            )
            if st.button("Reset All Staff Passwords to 'password'", type="primary", use_container_width=True):
                role_rows = db.query(
                    """
                    SELECT u.user_id
                    FROM User u
                    JOIN User_Role_Map urm ON urm.user_id = u.user_id
                    JOIN Role r ON r.role_id = urm.role_id
                    WHERE u.is_active = 1
                      AND r.name IN ('manager', 'kitchen_staff', 'cashier', 'courier')
                    """
                )
                if role_rows.empty:
                    st.info("No active staff users found for reset.")
                else:
                    pw_hash = bcrypt.hashpw(b"password", bcrypt.gensalt()).decode("utf-8")
                    updated = 0
                    for _, rr in role_rows.iterrows():
                        uid = int(rr["user_id"])
                        ok = db.execute(
                            "UPDATE User SET password_hash = :ph WHERE user_id = :uid",
                            {"ph": pw_hash, "uid": uid},
                        )
                        if ok:
                            updated += 1
                    db.log_audit_event(
                        actor_user_id=int(auth_user_id) if auth_user_id is not None else 0,
                        event_type="staff_password_reset",
                        entity_type="User",
                        entity_id=None,
                        details_json={"bulk_reset": True, "updated_users": updated},
                    )
                    st.success(f"Reset complete. Updated {updated} staff account(s) to password `password`.")

    elif role == "manager":
        st.markdown("<br><br>", unsafe_allow_html=True)
        t3, = st.tabs(["Reset Password"])

        with t3:
            section_header("Reset Staff Password")
            st.caption("Manager can reset passwords for staff in their own branch.")
            staff_for_reset = db.query(
                """
                SELECT u.user_id, u.full_name, u.email
                FROM User u
                WHERE u.is_active = 1
                  AND u.branch_id = :branch_id
                ORDER BY u.full_name
                """,
                {"branch_id": branch_id},
            )
            if staff_for_reset.empty:
                st.info("No active staff available for reset in your branch.")
            else:
                reset_map = {
                    f"{r['full_name']} ({r['email']})": int(r["user_id"])
                    for _, r in staff_for_reset.iterrows()
                }
                selected_staff = st.selectbox("Select Staff", list(reset_map.keys()), key="mgr_reset_staff_select")
                new_reset_password = st.text_input(
                    "New Temporary Password",
                    type="password",
                    key="mgr_reset_password_input",
                )
                if st.button("Reset Password", type="primary", use_container_width=True):
                    ok_pw, pw_msg = validate_staff_password_policy(new_reset_password)
                    if not ok_pw:
                        st.error(pw_msg)
                    else:
                        pw_hash = bcrypt.hashpw(
                            new_reset_password.encode("utf-8"),
                            bcrypt.gensalt(),
                        ).decode("utf-8")
                        target_user_id = reset_map[selected_staff]
                        ok = db.execute(
                            "UPDATE User SET password_hash = :ph WHERE user_id = :uid",
                            {"ph": pw_hash, "uid": target_user_id},
                        )
                        if ok:
                            db.log_audit_event(
                                actor_user_id=int(auth_user_id) if auth_user_id is not None else 0,
                                event_type="staff_password_reset",
                                entity_type="User",
                                entity_id=int(target_user_id),
                                details_json={"reset_by_role": role},
                            )
                            st.success("Password reset successful.")
                        else:
                            st.error("Password reset failed.")
