
import streamlit as st

STATUS_COLORS = {
    "pending":          ("#FFFFFF", "#F59E0B"),
    "confirmed":        ("#FFFFFF", "#3B82F6"),
    "preparing":        ("#FFFFFF", "#F97316"),
    "ready":            ("#FFFFFF", "#14B8A6"),
    "out_for_delivery": ("#FFFFFF", "#8B5CF6"),
    "delivered":        ("#FFFFFF", "#10B981"),
    "cancelled":        ("#FFFFFF", "#6B7280"),
    "completed":        ("#FFFFFF", "#10B981"),
    "failed":           ("#FFFFFF", "#6B7280"),
    "refunded":         ("#FFFFFF", "#6366F1"),
    "approved":         ("#FFFFFF", "#6366F1"),
    "rejected":         ("#FFFFFF", "#6B7280"),
    "active":           ("#FFFFFF", "#10B981"),
    "inactive":         ("#FFFFFF", "#6B7280"),
    "open":             ("#FFFFFF", "#10B981"),
    "closed":           ("#FFFFFF", "#6B7280"),
    "suspended":        ("#FFFFFF", "#6B7280"),
    "scheduled":        ("#FFFFFF", "#10B981"),
    "absent":           ("#FFFFFF", "#6B7280"),
    "assigned":         ("#FFFFFF", "#06B6D4"),
    "picked_up":        ("#FFFFFF", "#06B6D4"),
    "sent":             ("#FFFFFF", "#3B82F6"),
    "received":         ("#FFFFFF", "#10B981"),
    "draft":            ("#FFFFFF", "#6B7280"),
}

TIER_COLORS = {
    "Gold":   ("#F5B7A1", "#1A1A1A"),
    "Silver": ("#EAEAEA", "#1A1A1A"),
    "Bronze": ("#A0A0A0", "#1A1A1A"),
}


def inject_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Outfit:wght@300;400;600;700&display=swap');

        :root {
            --bg:      #050505;
            --bg2:     #161616;
            --bg3:     #202020;
            --accent:  #F5B7A1;
            --accent-soft: rgba(245, 183, 161, 0.15);
            --text:    #F8F8F8;
            --text2:   #9CA3AF;
            --serif:   'Playfair Display', serif;
            --sans:    'Outfit', sans-serif;
            --mono:    'IBM Plex Mono', monospace;
            --transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
        }

        html, body, [class*="css"], .stApp {
            background-color: var(--bg) !important;
            color: var(--text) !important;
            font-family: var(--sans) !important;
            line-height: 1.6 !important;
            scroll-behavior: smooth !important;
        }

        /* ── Headings ────────────────────────────────────────────────────── */
        h1, [data-testid="stHeader"] { font-size: 3.2rem !important; }
        h2 { font-size: 2.4rem !important; }
        h3 { font-size: 1.8rem !important; }

        h1, h2, h3, h4, h5, [data-testid="stHeader"] {
            font-family: var(--serif) !important;
            color: var(--accent) !important;
            text-transform: none !important;
            letter-spacing: 0.08em !important;
            font-weight: 700 !important;
            text-shadow: 0 4px 12px rgba(0,0,0,0.5) !important;
            line-height: 1.2 !important;
            margin-bottom: 1.5rem !important;
        }

        /* ── Sidebar ─────────────────────────────────────────────────────── */
        section[data-testid="stSidebar"] {
            background-color: var(--bg2) !important;
            border-right: 1px solid rgba(255,255,255,0.03) !important;
            box-shadow: 10px 0 30px rgba(0,0,0,0.5) !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] { display: none !important; }

        /* ── Cards & Containers ─────────────────────────────────────────── */
        [data-testid="metric-container"], .stMetric, .food-item-card, div[data-testid="stVerticalBlock"] > div[style*="background"] {
            background-color: var(--bg2) !important;
            border: 1px solid rgba(255,255,255,0.03) !important;
            border-radius: 12px !important;
            box-shadow: 0 20px 40px rgba(0,0,0,0.4) !important;
            padding: 1.8rem !important;
            transition: var(--transition) !important;
            backdrop-filter: blur(8px) !important;
        }
        [data-testid="metric-container"]:hover, .stMetric:hover {
            transform: translateY(-4px) !important;
            border-color: var(--accent-soft) !important;
            box-shadow: 0 30px 60px rgba(0,0,0,0.6) !important;
        }

        /* ── Metrics ─────────────────────────────────────────────────────── */
        [data-testid="stMetricLabel"] {
            color: var(--text2) !important;
            text-transform: uppercase !important;
            letter-spacing: 0.2em !important;
            font-size: 0.7rem !important;
            font-weight: 600 !important;
        }
        [data-testid="stMetricValue"] {
            color: var(--accent) !important;
            font-family: var(--sans) !important;
            font-weight: 700 !important;
            font-size: 2.2rem !important;
            letter-spacing: -0.02em !important;
        }

        /* ── Components ─────────────────────────────────────────────────── */
        .stButton button, .stDownloadButton button {
            background: linear-gradient(135deg, #F5B7A1 0%, #E89E84 100%) !important;
            color: #000 !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.15em !important;
            transition: var(--transition) !important;
            padding: 0.6rem 1.2rem !important;
            min-height: 42px !important;
            box-shadow: 0 8px 20px rgba(245, 183, 161, 0.2) !important;
        }
        .stButton button:hover {
            box-shadow: 0 12px 30px rgba(245, 183, 161, 0.4) !important;
            transform: scale(1.02) !important;
        }
        .stButton button:active {
            transform: scale(0.98) !important;
        }

        .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"], 
        .stNumberInput input, .stDateInput input {
            background-color: var(--bg3) !important;
            color: var(--text) !important;
            border: 1px solid rgba(255,255,255,0.08) !important;
            border-radius: 8px !important;
            padding: 0.75rem 1rem !important;
            transition: var(--transition) !important;
        }
        
        .stTextInput input:focus, .stTextArea textarea:focus, .stSelectbox [data-baseweb="select"]:focus,
        .stNumberInput input:focus, .stDateInput input:focus {
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 4px var(--accent-soft) !important;
            outline: none !important;
        }

        /* ── Tabs ────────────────────────────────────────────────────────── */
        .stTabs [data-baseweb="tab-list"] { border-bottom: 2px solid var(--bg3) !important; gap: 12px !important; }
        .stTabs [data-baseweb="tab"] { 
            background-color: transparent !important; 
            color: var(--text2) !important; 
            border: none !important;
            padding: 12px 24px !important;
            transition: var(--transition) !important;
        }
        .stTabs [aria-selected="true"] { 
            color: var(--accent) !important; 
            border-bottom: 2px solid var(--accent) !important;
            font-weight: 700 !important;
        }
        .stTabs [aria-selected="true"]:hover { color: var(--accent) !important; }

        /* ── Inputs ──────────────────────────────────────────────────────── */
        label, [data-testid="stWidgetLabel"] p {
            color: var(--text2) !important;
            text-transform: uppercase !important;
            letter-spacing: 0.12em !important;
            font-weight: 700 !important;
            font-size: 0.75rem !important;
            font-family: var(--sans) !important;
        }
        
        /* ── Tables & Dataframes ────────────────────────────────────────── */
        table { border: none !important; width: 100% !important; border-collapse: collapse !important; }
        th {
            color: var(--accent) !important;
            text-transform: uppercase !important;
            letter-spacing: 0.15em !important;
            border-bottom: 2px solid rgba(245, 183, 161, 0.2) !important;
            background: transparent !important;
            text-align: left !important;
            padding: 12px 8px !important;
        }
        td {
            border-bottom: 1px solid rgba(255,255,255,0.05) !important;
            color: var(--text) !important;
            font-size: 0.85rem !important;
            padding: 10px 8px !important;
        }
        tr:hover td { background: rgba(245, 183, 161, 0.05) !important; }
        
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            background-color: var(--bg) !important;
            border: 1px solid rgba(245, 183, 161, 0.1) !important;
            border-radius: 12px !important;
            overflow: hidden !important;
        }

        /* ── Misc ────────────────────────────────────────────────────────── */
        #MainMenu, footer { visibility: hidden !important; }
        header { background-color: transparent !important; }
        hr { border-color: rgba(255,255,255,0.05) !important; }
        
        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: var(--bg); }
        ::-webkit-scrollbar-thumb { background: var(--bg3); border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: var(--accent); }
        
        div[data-testid="stNotification"] {
            background-color: var(--bg2) !important;
            color: var(--text) !important;
            border-left: 4px solid var(--accent) !important;
            border-radius: 12px !important;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )




def status_badge(status: str) -> str:
    if status is None:
        return '<span style="color:#666;font-size:10px;">UNKNOWN</span>'
    
    status_lower = str(status).lower()
    fg, bg = STATUS_COLORS.get(status_lower, ("#EAEAEA", "#1A1A1A"))
    return (
        f'<span style="display:inline-block;padding:5px 12px;border-radius:999px;'
        f'background:{bg};color:{fg};font-size:10px;font-weight:700;'
        f'font-family:var(--sans);letter-spacing:0.1em;'
        f'box-shadow:0 2px 8px rgba(0,0,0,0.25);'
        f'border:1px solid rgba(255, 255, 255, 0.08);">{str(status).upper()}</span>'
    )


def tier_badge(tier: str) -> str:
    fg, bg = TIER_COLORS.get(tier, ("#EAEAEA", "#1A1A1A"))
    return (
        f'<span style="display:inline-block;padding:2px 12px;border-radius:4px;'
        f'background:{bg};color:{fg};font-size:10px;font-weight:700;'
        f'font-family:var(--sans);letter-spacing:0.1em;box-shadow:0 2px 8px rgba(0,0,0,0.4);">'
        f'{tier.upper()}</span>'
    )




def page_header(title: str, subtitle: str = ""):
    st.markdown(
        f"""
        <div style="margin-bottom:2.5rem;padding-bottom:1rem;">
          <div style="font-family:var(--serif);font-size:2.8rem;
                      font-weight:700;color:var(--accent);text-transform:uppercase;
                      letter-spacing:0.3em;line-height:1.1;">{title}</div>
          <div style="font-size:0.9rem;color:var(--text2);margin-top:10px;
                      letter-spacing:0.1em;font-family:var(--sans);">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str):
    st.markdown(
        f'<div style="font-family:var(--serif);font-size:0.9rem;'
        f'text-transform:uppercase;letter-spacing:0.2em;color:var(--accent);font-weight:700;'
        f'margin:2.5rem 0 1.2rem 0;">{title}</div>',
        unsafe_allow_html=True,
    )


def alert_card(title: str, subtitle: str, detail: str, color: str = "#F5B7A1"):
    st.markdown(
        f"""
        <div style="background:var(--bg2);border:none;
                    border-left:4px solid {color};border-radius:12px;
                    padding:1.2rem 1.8rem;margin-bottom:1rem;
                    box-shadow:0 15px 35px rgba(0,0,0,0.3);">
          <div style="color:{color};font-weight:700;font-size:1.1rem;
                      text-transform:uppercase;letter-spacing:0.15em;font-family:var(--serif);">{title}</div>
          <div style="color:var(--text);font-size:0.85rem;margin-top:6px;font-family:var(--sans);">{subtitle}</div>
          <div style="color:var(--text2);font-size:0.8rem;margin-top:8px;font-family:var(--sans);">{detail}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )




def pending_action_card(action_type: str, ref_id: str, status: str, color: str = "#F5B7A1"):
    st.markdown(
        f"""<div style="background:#1A1A1A;border:none;
                    border-left:3px solid {color};border-radius:6px;
                    padding:0.7rem 1.2rem;margin-bottom:0.5rem;
                    display:flex;justify-content:space-between;
                    font-family:var(--sans);font-size:0.85rem;
                    box-shadow:0 4px 12px rgba(0,0,0,0.3);">
          <span style="color:#EAEAEA;font-weight:500;">{action_type} #{ref_id}</span>
          <span style="color:{color};text-transform:uppercase;font-weight:800;font-size:0.75rem;letter-spacing:0.1em;">{status}</span></div>""",
        unsafe_allow_html=True,
    )




def sidebar_logo():
    st.sidebar.markdown(
        """
        <div style="padding:2rem 1rem;text-align:center;margin-bottom:1rem;">
          <div style="font-family:var(--serif);font-size:1.4rem;
                      font-weight:700;color:var(--accent);letter-spacing:0.25em;">GHOST KITCHEN</div>
          <div style="font-size:0.7rem;text-transform:uppercase;letter-spacing:0.4em;
                      color:var(--text2);margin-top:0.8rem;font-family:var(--sans);font-weight:600;">The Art of Dining</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_nav_label(label: str):
    st.sidebar.markdown(
        f'<div style="font-family:var(--serif);font-size:0.65rem;'
        f'text-transform:uppercase;letter-spacing:0.2em;color:var(--text2);'
        f'padding:1.5rem 0.5rem 0.5rem 0.5rem;font-weight:700;">{label}</div>',
        unsafe_allow_html=True,
    )


def sidebar_user_panel(name: str, role: str):
    st.sidebar.markdown(
        f"""
        <div style="padding:1.2rem;margin:1rem 0;
                    background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.03);
                    border-radius:12px;box-shadow:inset 0 2px 10px rgba(0,0,0,0.5);">
          <div style="font-size:0.95rem;font-weight:700;color:var(--text);
                      font-family:var(--sans);letter-spacing:0.02em;">{name}</div>
          <div style="font-size:0.65rem;text-transform:uppercase;letter-spacing:0.2em;
                      color:var(--accent);margin-top:0.6rem;font-family:var(--serif);
                      font-weight: 700;">{role}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )