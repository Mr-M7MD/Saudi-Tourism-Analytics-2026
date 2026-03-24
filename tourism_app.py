import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ──────────────────────────────────────────────────────────────────────────────
# PAGE CONFIGURATION
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Saudi Tourism Analytics 2026",
    page_icon="🇸🇦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────────────────────────────────────
# PREMIUM CITY COLOR PALETTE (Vibrant Dark Mode Accents)
# ──────────────────────────────────────────────────────────────────────────────
CITY_COLORS = {
    "Riyadh": "#6C5CE7",    # Royal Purple
    "NEOM": "#00D2FF",      # Electric Cyan
    "AlUla": "#FFA502",     # Desert Gold
    "Jeddah": "#FF6B6B",    # Coral Red
    "Abha": "#2ED573",      # Highland Green
    # Arabic mapped names
    "الرياض": "#6C5CE7",
    "نيوم": "#00D2FF",
    "العلا": "#FFA502",
    "جدة": "#FF6B6B",
    "أبها": "#2ED573",
}

NATIONALITY_COLORS = {
    "Saudi": "#FFD700",
    "GCC": "#00CEC9",
    "International": "#E056A0",
    "سعودي": "#FFD700",
    "خليجي": "#00CEC9",
    "دولي": "#E056A0",
}


# ──────────────────────────────────────────────────────────────────────────────
# UTILITY: Revenue Formatting (Abbreviated Style)
# ──────────────────────────────────────────────────────────────────────────────
def format_revenue(value, lang="English"):
    """Formats revenue into clean abbreviated notation: 29.5M SAR / 150K SAR."""
    currency = "SAR" if lang == "English" else "ريال"
    if abs(value) >= 1_000_000_000:
        return f"{value / 1_000_000_000:.1f}B {currency}"
    elif abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M {currency}"
    elif abs(value) >= 1_000:
        return f"{value / 1_000:.1f}K {currency}"
    else:
        return f"{value:,.0f} {currency}"


# ──────────────────────────────────────────────────────────────────────────────
# LANGUAGE TOGGLE (Sidebar — first element)
# ──────────────────────────────────────────────────────────────────────────────
lang = st.sidebar.radio("🌐 Language / اللغة", ["English", "العربية"])
is_ar = lang == "العربية"


# ──────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS — Premium Dark Mode + RTL/LTR Dynamic Styling
# ──────────────────────────────────────────────────────────────────────────────
direction = "rtl" if is_ar else "ltr"
text_align = "right" if is_ar else "left"
font_family = "'Cairo', sans-serif"

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700;900&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,0,0');

    /* ── Global Reset ─────────────────────────────────────── */
    html, body, [class*="css"], .stMarkdown, .stText,
    h1, h2, h3, h4, h5, h6, p, label, li, td, th {{
        font-family: {font_family} !important;
    }}
    span:not(.material-symbols-rounded):not(.material-symbols-outlined):not([data-testid="stIconMaterial"]), 
    div:not(.material-symbols-rounded):not(.material-symbols-outlined) {{
        font-family: {font_family} !important;
    }}
    .material-symbols-rounded, .material-symbols-outlined, [data-testid="stIconMaterial"], [data-testid="collapsedControl"] * {{
        font-family: 'Material Symbols Rounded', 'Material Symbols Outlined' !important;
    }}

    /* ── RTL for content only (NOT sidebar position) ──────── */
    .main .block-container, .main .block-container * {{
        direction: {direction};
    }}

    /* ── Dark Mode Background ─────────────────────────────── */
    .stApp {{
        background: linear-gradient(145deg, #0a0e1a 0%, #111827 50%, #0d1321 100%);
        color: #e2e8f0;
    }}

    /* ── Main Container ───────────────────────────────────── */
    .block-container {{
        max-width: 100% !important;
        padding: 2rem 2.5rem !important;
    }}

    /* ── Sidebar — ALWAYS pinned LEFT ──────────────────────── */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #111827 0%, #1a1f36 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.06);
        border-left: none !important;
        left: 0 !important;
        right: auto !important;
        direction: ltr;
        min-width: 280px !important;
        width: 300px !important;
    }}
    section[data-testid="stSidebar"] > div {{
        direction: {direction};
    }}
    section[data-testid="stSidebar"] * {{
        text-align: {text_align} !important;
    }}
    section[data-testid="stSidebar"] .stRadio label,
    section[data-testid="stSidebar"] .stMultiSelect label {{
        color: #cbd5e1 !important;
        font-size: 0.95rem !important;
    }}

    /* ── Sidebar collapse button — hide ALL label text, keep arrow only ── */
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{
        display: flex;
        align-items: center;
        justify-content: flex-end;
        padding: 8px 12px !important;
        overflow: hidden;
        max-height: 50px;
    }}
    /* Hide any text/label inside sidebar header */
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] > span,
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] > div:not(:has(button)),
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] > p {{
        display: none !important;
    }}

    /* When sidebar is collapsed — keep expand button on LEFT */
    [data-testid="collapsedControl"] {{
        left: 0 !important;
        right: auto !important;
        direction: ltr !important;
    }}

    /* ── KPI Cards ────────────────────────────────────────── */
    .kpi-card {{
        background: linear-gradient(135deg, rgba(30,41,59,0.85) 0%, rgba(15,23,42,0.95) 100%);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        padding: 24px 18px;
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.08);
        text-align: center;
        transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
        min-height: 110px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
    }}
    .kpi-card::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6C5CE7, #00D2FF, #FFA502, #FF6B6B, #2ED573);
    }}
    .kpi-card:hover {{
        transform: translateY(-6px);
        border-color: rgba(108,92,231,0.3);
        box-shadow: 0 20px 40px rgba(0,0,0,0.4);
    }}
    .kpi-label {{
        color: #94a3b8;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 6px;
        text-transform: uppercase;
        letter-spacing: 0.3px;
        white-space: nowrap;
        overflow: visible;
        word-break: keep-all;
    }}
    .kpi-value {{
        font-size: 1.65rem;
        font-weight: 900;
        background: linear-gradient(135deg, #e2e8f0, #ffffff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        white-space: nowrap;
    }}
    .kpi-value.revenue {{ background: linear-gradient(135deg, #6C5CE7, #a78bfa); -webkit-background-clip: text; background-clip: text; }}
    .kpi-value.guests {{ background: linear-gradient(135deg, #2ED573, #7bed9f); -webkit-background-clip: text; background-clip: text; }}
    .kpi-value.bookings {{ background: linear-gradient(135deg, #FFA502, #ffc048); -webkit-background-clip: text; background-clip: text; }}
    .kpi-value.avg {{ background: linear-gradient(135deg, #00D2FF, #74b9ff); -webkit-background-clip: text; background-clip: text; }}

    /* ── Section Headers ──────────────────────────────────── */
    .section-header {{
        color: #e2e8f0;
        text-align: {text_align};
        font-weight: 700;
        font-size: 1.4rem;
        margin-top: 2rem;
        margin-bottom: 0.8rem;
        padding-bottom: 10px;
        border-bottom: 2px solid rgba(108,92,231,0.3);
        direction: {direction};
        word-wrap: break-word;
        overflow-wrap: break-word;
    }}

    /* ── Dashboard Title ──────────────────────────────────── */
    .dashboard-title {{
        text-align: center;
        padding: 20px 0 5px 0;
    }}
    .dashboard-title h1 {{
        font-size: 2rem;
        font-weight: 900;
        background: linear-gradient(135deg, #6C5CE7 0%, #00D2FF 50%, #FFA502 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0;
    }}
    .dashboard-subtitle {{
        text-align: center;
        color: #64748b;
        font-size: 0.95rem;
        font-weight: 400;
        margin-bottom: 1.5rem;
    }}

    /* ── Insight Cards ────────────────────────────────────── */
    .insight-card {{
        background: linear-gradient(135deg, rgba(30,41,59,0.8), rgba(15,23,42,0.9));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 14px;
        direction: {direction};
        text-align: {text_align};
        word-wrap: break-word;
        overflow-wrap: break-word;
    }}
    .insight-card h4 {{
        color: #FFA502;
        margin: 0 0 6px 0;
        font-weight: 700;
        font-size: 1rem;
    }}
    .insight-card p {{
        color: #cbd5e1;
        margin: 0;
        line-height: 1.65;
        font-size: 0.9rem;
    }}

    /* ── AI Recommendation Cards ──────────────────────────── */
    .rec-card {{
        background: linear-gradient(135deg, rgba(108,92,231,0.1), rgba(0,210,255,0.08));
        border-left: 4px solid #6C5CE7;
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 14px;
        direction: {direction};
        text-align: {text_align};
    }}
    .rec-card.rtl {{
        border-left: none;
        border-right: 4px solid #6C5CE7;
    }}
    .rec-card h4 {{
        color: #a78bfa;
        margin: 0 0 8px 0;
        font-weight: 700;
        font-size: 1.05rem;
    }}
    .rec-card p {{
        color: #cbd5e1;
        margin: 0;
        line-height: 1.7;
        font-size: 0.88rem;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }}

    /* ── Developer Branding Footer ────────────────────────── */
    .dev-footer {{
        text-align: center;
        padding: 40px 20px 30px 20px;
        margin-top: 50px;
        border-top: 1px solid rgba(255,255,255,0.06);
    }}
    .dev-footer .dev-name {{
        font-size: 1.45rem;
        font-weight: 800;
        background: linear-gradient(135deg, #FFD700 0%, #DAA520 40%, #C0C0C0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 4px;
    }}
    .dev-footer .dev-title {{
        color: #94a3b8;
        font-size: 1rem;
        font-weight: 500;
        margin-bottom: 4px;
    }}
    .dev-footer .dev-location {{
        color: #64748b;
        font-size: 0.88rem;
        font-style: italic;
    }}

    /* ── Data Table ────────────────────────────────────────── */
    .stDataFrame {{
        border-radius: 12px;
        overflow: hidden;
    }}
    .stDataFrame td, .stDataFrame th {{
        font-size: 0.88rem !important;
        padding: 8px 10px !important;
        white-space: nowrap;
    }}

    /* ── Plotly Charts Override ────────────────────────────── */
    .stPlotlyChart {{
        border-radius: 14px;
        overflow: visible;
    }}

    /* ── Divider ──────────────────────────────────────────── */
    .premium-divider {{
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(108,92,231,0.4), transparent);
        margin: 24px 0;
        border: none;
    }}

    /* ── Show Streamlit Default Elements (Menu, Settings) ─── */
    #MainMenu {{ visibility: visible; }}
    footer {{ visibility: visible; }}

    /* ── Responsive: ensure readability at 100% zoom ──────── */
    @media screen and (max-width: 1400px) {{
        .kpi-label {{ font-size: 0.78rem !important; }}
        .kpi-value {{ font-size: 1.4rem !important; }}
        .section-header {{ font-size: 1.2rem !important; }}
        .dashboard-title h1 {{ font-size: 1.7rem !important; }}
    }}
    @media screen and (max-width: 1100px) {{
        .kpi-label {{ font-size: 0.72rem !important; }}
        .kpi-value {{ font-size: 1.2rem !important; }}
    }}
    </style>

""", unsafe_allow_html=True)



# ──────────────────────────────────────────────────────────────────────────────
# DATA LOADING & VALIDATION
# ──────────────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("saudi_tourism_2026.csv")
    df['Booking Date'] = pd.to_datetime(df['Booking Date'])
    # Ensure numeric columns are properly typed
    df['Revenue'] = pd.to_numeric(df['Revenue'], errors='coerce').fillna(0)
    df['Number of Guests'] = pd.to_numeric(df['Number of Guests'], errors='coerce').fillna(0).astype(int)
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("⛔ Data source 'saudi_tourism_2026.csv' not located. Ensure the file resides in the project root directory.")
    st.stop()

# ── Arabic Name Mapping ──
if is_ar:
    dest_map = {"AlUla": "العلا", "Riyadh": "الرياض", "Jeddah": "جدة", "NEOM": "نيوم", "Abha": "أبها"}
    nat_map = {"Saudi": "سعودي", "GCC": "خليجي", "International": "دولي"}
    pkg_map = {"Luxury Desert Camp": "مخيم صحراوي فاخر", "5-Star Hotel": "فندق 5 نجوم", "Adventure Tour": "جولة مغامرات", "Historical Tour": "جولة تاريخية"}
    df['Destination'] = df['Destination'].map(dest_map).fillna(df['Destination'])
    df['Visitor Nationality'] = df['Visitor Nationality'].map(nat_map).fillna(df['Visitor Nationality'])
    df['Package Type'] = df['Package Type'].map(pkg_map).fillna(df['Package Type'])


# ──────────────────────────────────────────────────────────────────────────────
# SIDEBAR FILTERS
# ──────────────────────────────────────────────────────────────────────────────
st.sidebar.markdown("<br>", unsafe_allow_html=True)

if is_ar:
    st.sidebar.markdown(f"<h3 style='color:#e2e8f0; text-align:right;' dir='rtl'>🎯 عوامل التصفية التحليلية</h3>", unsafe_allow_html=True)
    destinations = st.sidebar.multiselect("تصفية حسب الوجهة:", df['Destination'].unique(), default=df['Destination'].unique())
    nationalities = st.sidebar.multiselect("تصفية حسب شريحة الزوار:", df['Visitor Nationality'].unique(), default=df['Visitor Nationality'].unique())
else:
    st.sidebar.markdown(f"<h3 style='color:#e2e8f0;'>🎯 Analytical Filters</h3>", unsafe_allow_html=True)
    destinations = st.sidebar.multiselect("Filter by Destination:", df['Destination'].unique(), default=df['Destination'].unique())
    nationalities = st.sidebar.multiselect("Filter by Visitor Segment:", df['Visitor Nationality'].unique(), default=df['Visitor Nationality'].unique())

# ── Sidebar Developer Branding ──
st.sidebar.markdown("<br><hr style='border-color:rgba(255,255,255,0.08);'><br>", unsafe_allow_html=True)
if is_ar:
    st.sidebar.markdown("""
        <div style="text-align:center; font-family:'Cairo',sans-serif; padding:10px 0;" dir='rtl'>
            <p style="margin-bottom:2px; color:#94a3b8; font-size:0.82rem; font-weight:600; text-transform:uppercase; letter-spacing:1px;">مطور المشروع</p>
            <h4 style="background:linear-gradient(135deg,#FFD700,#DAA520); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; margin:4px 0;">محمد عايض المطيري</h4>
            <p style="margin:2px 0; font-size:0.82rem; color:#64748b;">MIS Graduate | Data Analytics Specialist</p>
            <p style="margin:2px 0; font-size:0.78rem; color:#475569; font-style:italic;">كيب تاون، جنوب أفريقيا 🇿🇦</p>
        </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown("""
        <div style="text-align:center; font-family:'Cairo',sans-serif; padding:10px 0;">
            <p style="margin-bottom:2px; color:#94a3b8; font-size:0.82rem; font-weight:600; text-transform:uppercase; letter-spacing:1px;">Project Developer</p>
            <h4 style="background:linear-gradient(135deg,#FFD700,#DAA520); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; margin:4px 0;">Mohammed Ayed Al-Mutairi</h4>
            <p style="margin:2px 0; font-size:0.82rem; color:#64748b;">MIS Graduate | Data Analytics Specialist</p>
            <p style="margin:2px 0; font-size:0.78rem; color:#475569; font-style:italic;">Cape Town, South Africa 🇿🇦</p>
        </div>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# APPLY FILTERS
# ──────────────────────────────────────────────────────────────────────────────
filtered_df = df[
    (df['Destination'].isin(destinations)) &
    (df['Visitor Nationality'].isin(nationalities))
]


# ──────────────────────────────────────────────────────────────────────────────
# DASHBOARD HEADER
# ──────────────────────────────────────────────────────────────────────────────
if is_ar:
    st.markdown("""
        <div class='dashboard-title'><h1>🇸🇦 تحليلات السياحة السعودية 2026</h1></div>
        <p class='dashboard-subtitle' dir='rtl'>لوحة ذكاء الأعمال التفاعلية — رؤية 2030 · تحليل استراتيجي · محرك قرارات مدعوم بالذكاء الاصطناعي</p>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <div class='dashboard-title'><h1>🇸🇦 Saudi Tourism Analytics 2026</h1></div>
        <p class='dashboard-subtitle'>Interactive BI Dashboard — Vision 2030 · Strategic Analysis · AI-Powered Decision Engine</p>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# KEY PERFORMANCE INDICATORS (KPIs)
# ──────────────────────────────────────────────────────────────────────────────
total_revenue = filtered_df['Revenue'].sum()
total_guests = filtered_df['Number of Guests'].sum()
total_bookings = len(filtered_df)
avg_rev_per_booking = total_revenue / total_bookings if total_bookings > 0 else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    label = "إجمالي الإيرادات" if is_ar else "Aggregate Revenue"
    st.markdown(f"""<div class='kpi-card'>
        <div class='kpi-label'>{label}</div>
        <div class='kpi-value revenue'>{format_revenue(total_revenue, lang)}</div>
    </div>""", unsafe_allow_html=True)

with col2:
    label = "إجمالي الضيوف" if is_ar else "Total Guest Volume"
    st.markdown(f"""<div class='kpi-card'>
        <div class='kpi-label'>{label}</div>
        <div class='kpi-value guests'>{total_guests:,}</div>
    </div>""", unsafe_allow_html=True)

with col3:
    label = "إجمالي الحجوزات" if is_ar else "Booking Transactions"
    st.markdown(f"""<div class='kpi-card'>
        <div class='kpi-label'>{label}</div>
        <div class='kpi-value bookings'>{total_bookings:,}</div>
    </div>""", unsafe_allow_html=True)

with col4:
    label = "متوسط الإيراد لكل حجز" if is_ar else "Avg. Revenue / Booking"
    st.markdown(f"""<div class='kpi-card'>
        <div class='kpi-label'>{label}</div>
        <div class='kpi-value avg'>{format_revenue(avg_rev_per_booking, lang)}</div>
    </div>""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# PLOTLY CHART TEMPLATE (Dark Mode)
# ──────────────────────────────────────────────────────────────────────────────
CHART_LAYOUT = dict(
    font=dict(family="Cairo, sans-serif", color="#e2e8f0"),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(t=60, b=40, l=40, r=40),
    legend=dict(
        font=dict(size=12, color="#94a3b8"),
        bgcolor="rgba(0,0,0,0)",
        borderwidth=0,
        orientation="h",
        yanchor="bottom",
        y=-0.25,
        xanchor="center",
        x=0.5,
    ),
)


# ──────────────────────────────────────────────────────────────────────────────
# CHART 1: Revenue Distribution by Destination (Donut)
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("<div class='premium-divider'></div>", unsafe_allow_html=True)

title = "توزيع الإيرادات حسب الوجهة" if is_ar else "Revenue Distribution by Destination"
st.markdown(f"<div class='section-header'>📊 {title}</div>", unsafe_allow_html=True)

if not filtered_df.empty:
    rev_by_dest = filtered_df.groupby('Destination')['Revenue'].sum().reset_index()
    color_list = [CITY_COLORS.get(d, "#6C5CE7") for d in rev_by_dest['Destination']]

    fig_donut = go.Figure(data=[go.Pie(
        labels=rev_by_dest['Destination'],
        values=rev_by_dest['Revenue'],
        hole=0.55,
        marker=dict(colors=color_list, line=dict(color='#0a0e1a', width=2)),
        textinfo='label+percent',
        textfont=dict(size=13, family="Cairo"),
        hovertemplate="<b>%{label}</b><br>Revenue: %{value:,.0f} SAR<br>Share: %{percent}<extra></extra>",
    )])
    fig_donut.update_layout(
        **CHART_LAYOUT,
        title="",
        showlegend=True,
        height=480,
        annotations=[dict(
            text=f"<b>{format_revenue(total_revenue, lang)}</b>",
            x=0.5, y=0.5, font_size=18, font_color="#e2e8f0",
            font_family="Cairo", showarrow=False,
        )]
    )
    st.plotly_chart(fig_donut, width='stretch', key='chart_donut')
else:
    st.info("No data available for the current filter selection." if not is_ar else "لا توجد بيانات متاحة وفق التصفية الحالية.")


# ──────────────────────────────────────────────────────────────────────────────
# CHART 2: Guest Volume by Visitor Segment (Bar)
# ──────────────────────────────────────────────────────────────────────────────
title = "حجم الضيوف حسب شريحة الزوار" if is_ar else "Guest Volume by Visitor Segment"
st.markdown(f"<div class='section-header'>👥 {title}</div>", unsafe_allow_html=True)

if not filtered_df.empty:
    guests_by_nat = filtered_df.groupby('Visitor Nationality')['Number of Guests'].sum().reset_index()
    nat_colors = [NATIONALITY_COLORS.get(n, "#6C5CE7") for n in guests_by_nat['Visitor Nationality']]

    fig_bar = go.Figure(data=[go.Bar(
        x=guests_by_nat['Visitor Nationality'],
        y=guests_by_nat['Number of Guests'],
        marker=dict(
            color=nat_colors,
            line=dict(width=0),
            cornerradius=6,
        ),
        text=guests_by_nat['Number of Guests'].apply(lambda x: f"{x:,}"),
        textposition='outside',
        textfont=dict(color="#e2e8f0", size=13, family="Cairo"),
        hovertemplate="<b>%{x}</b><br>Guests: %{y:,}<extra></extra>",
    )])
    fig_bar.update_layout(
        **CHART_LAYOUT,
        title="",
        xaxis=dict(title="", showgrid=False, color="#94a3b8"),
        yaxis=dict(title="", showgrid=True, gridcolor="rgba(255,255,255,0.04)", color="#94a3b8"),
        showlegend=False,
        height=420,
    )
    st.plotly_chart(fig_bar, width='stretch', key='chart_bar')


# ──────────────────────────────────────────────────────────────────────────────
# CHART 3: Revenue by Package Type (Horizontal Bar)
# ──────────────────────────────────────────────────────────────────────────────
title = "تحليل الإيرادات حسب نوع الباقة" if is_ar else "Revenue Breakdown by Package Category"
st.markdown(f"<div class='section-header'>🏷️ {title}</div>", unsafe_allow_html=True)

if not filtered_df.empty:
    rev_by_pkg = filtered_df.groupby('Package Type')['Revenue'].sum().reset_index().sort_values('Revenue', ascending=True)
    pkg_colors = ['#6C5CE7', '#00D2FF', '#FFA502', '#FF6B6B']

    fig_hbar = go.Figure(data=[go.Bar(
        y=rev_by_pkg['Package Type'],
        x=rev_by_pkg['Revenue'],
        orientation='h',
        marker=dict(color=pkg_colors[:len(rev_by_pkg)], cornerradius=6),
        text=rev_by_pkg['Revenue'].apply(lambda x: format_revenue(x, lang)),
        textposition='outside',
        textfont=dict(color="#e2e8f0", size=12, family="Cairo"),
        hovertemplate="<b>%{y}</b><br>Revenue: %{x:,.0f} SAR<extra></extra>",
    )])
    fig_hbar.update_layout(
        **CHART_LAYOUT,
        title="",
        xaxis=dict(title="", showgrid=True, gridcolor="rgba(255,255,255,0.04)", color="#94a3b8"),
        yaxis=dict(title="", showgrid=False, color="#e2e8f0"),
        showlegend=False,
        height=380,
    )
    st.plotly_chart(fig_hbar, width='stretch', key='chart_hbar')


# ──────────────────────────────────────────────────────────────────────────────
# CHART 4: Revenue Trend Over Time (Area/Line — Monthly)
# ──────────────────────────────────────────────────────────────────────────────
title = "اتجاه الإيرادات الشهرية — تحليل السلاسل الزمنية" if is_ar else "Monthly Revenue Trajectory — Time-Series Analysis"
st.markdown(f"<div class='section-header'>📈 {title}</div>", unsafe_allow_html=True)

if not filtered_df.empty:
    monthly_rev = filtered_df.set_index('Booking Date').resample('ME')['Revenue'].sum().reset_index()

    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(
        x=monthly_rev['Booking Date'],
        y=monthly_rev['Revenue'],
        mode='lines+markers',
        line=dict(color='#6C5CE7', width=3, shape='spline'),
        marker=dict(size=7, color='#a78bfa', line=dict(width=2, color='#6C5CE7')),
        fill='tozeroy',
        fillcolor='rgba(108,92,231,0.08)',
        hovertemplate="<b>%{x|%b %Y}</b><br>Revenue: %{y:,.0f} SAR<extra></extra>",
    ))

    # Annotate peak month
    if len(monthly_rev) > 0:
        peak_idx = monthly_rev['Revenue'].idxmax()
        peak_row = monthly_rev.loc[peak_idx]
        peak_label = "ذروة الإيرادات" if is_ar else "Peak Revenue"
        fig_line.add_annotation(
            x=peak_row['Booking Date'], y=peak_row['Revenue'],
            text=f"🔺 {peak_label}<br>{format_revenue(peak_row['Revenue'], lang)}",
            showarrow=True, arrowhead=2,
            font=dict(size=11, color="#FFA502", family="Cairo"),
            bgcolor="rgba(15,23,42,0.85)", bordercolor="#FFA502", borderwidth=1,
            arrowcolor="#FFA502",
        )

    fig_line.update_layout(
        **CHART_LAYOUT,
        title="",
        xaxis=dict(title="", showgrid=False, color="#94a3b8"),
        yaxis=dict(title="", showgrid=True, gridcolor="rgba(255,255,255,0.04)", color="#94a3b8"),
        hovermode="x unified",
        showlegend=False,
        height=440,
    )
    st.plotly_chart(fig_line, width='stretch', key='chart_line')


# ──────────────────────────────────────────────────────────────────────────────
# CHART 5: Destination Revenue Comparison (Grouped Bar by Nationality)
# ──────────────────────────────────────────────────────────────────────────────
title = "تحليل الإيرادات المقارن — الوجهات × شرائح الزوار" if is_ar else "Comparative Revenue Analysis — Destinations × Visitor Segments"
st.markdown(f"<div class='section-header'>🔄 {title}</div>", unsafe_allow_html=True)

if not filtered_df.empty:
    pivot_data = filtered_df.groupby(['Destination', 'Visitor Nationality'])['Revenue'].sum().reset_index()

    fig_grouped = px.bar(
        pivot_data, x='Destination', y='Revenue', color='Visitor Nationality',
        barmode='group',
        color_discrete_map=NATIONALITY_COLORS,
        text_auto='.2s',
    )
    fig_grouped.update_layout(
        **CHART_LAYOUT,
        title="",
        xaxis=dict(title="", showgrid=False, color="#94a3b8"),
        yaxis=dict(title="", showgrid=True, gridcolor="rgba(255,255,255,0.04)", color="#94a3b8"),
        height=460,
        legend_title_text=("شريحة الزوار" if is_ar else "Visitor Segment"),
    )
    fig_grouped.update_traces(textfont=dict(color="#e2e8f0", size=10, family="Cairo"), marker_cornerradius=4)
    st.plotly_chart(fig_grouped, width='stretch', key='chart_grouped')


# ──────────────────────────────────────────────────────────────────────────────
# BOOKINGS DATA TABLE (Clean Dates — No Timestamps)
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("<div class='premium-divider'></div>", unsafe_allow_html=True)

title = "بيانات الحجوزات الأخيرة" if is_ar else "Recent Booking Transactions"
st.markdown(f"<div class='section-header'>📋 {title}</div>", unsafe_allow_html=True)

display_df = filtered_df.sort_values(by='Booking Date', ascending=False).head(50).copy()
display_df['Booking Date'] = display_df['Booking Date'].dt.strftime('%Y-%m-%d')
display_df['Revenue'] = display_df['Revenue'].apply(lambda x: format_revenue(x, lang))

if is_ar:
    display_df = display_df.rename(columns={
        'Booking Date': 'تاريخ الحجز',
        'Destination': 'الوجهة',
        'Package Type': 'نوع الباقة',
        'Visitor Nationality': 'جنسية الزائر',
        'Season/Event': 'الموسم/الفعالية',
        'Number of Guests': 'عدد الضيوف',
        'Revenue': 'الإيرادات',
    })

st.dataframe(display_df, width='stretch', hide_index=True)


# ──────────────────────────────────────────────────────────────────────────────
# STRATEGIC AI INSIGHTS & EXECUTIVE RECOMMENDATIONS
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("<div class='premium-divider'></div>", unsafe_allow_html=True)

title = "محرك القرارات الاستراتيجية — تحليلات الذكاء الاصطناعي" if is_ar else "Strategic Decision Engine — AI-Powered Analytics"
st.markdown(f"<div class='section-header'>🧠 {title}</div>", unsafe_allow_html=True)

if not filtered_df.empty and total_bookings > 0:
    # ── Accurate Calculations ──
    rev_by_city = filtered_df.groupby('Destination')['Revenue'].sum()
    most_profitable_city = rev_by_city.idxmax()
    most_profitable_rev = rev_by_city.max()

    guests_by_nat = filtered_df.groupby('Visitor Nationality')['Number of Guests'].sum()
    top_growth_segment = guests_by_nat.idxmax()
    top_growth_count = guests_by_nat.max()

    # Revenue per guest by city (efficiency metric)
    rev_per_guest = filtered_df.groupby('Destination').apply(
        lambda x: x['Revenue'].sum() / x['Number of Guests'].sum() if x['Number of Guests'].sum() > 0 else 0,
        include_groups=False
    )
    most_efficient_city = rev_per_guest.idxmax()

    # Seasonal peak detection
    monthly = filtered_df.set_index('Booking Date').resample('ME')['Revenue'].sum()
    if len(monthly) > 0:
        peak_month_dt = monthly.idxmax()
        peak_month_name = peak_month_dt.strftime('%B %Y')
    else:
        peak_month_name = "N/A"

    # YoY growth (if multi-year data)
    filtered_df_temp = filtered_df.copy()
    filtered_df_temp['Year'] = filtered_df_temp['Booking Date'].dt.year
    yearly_rev = filtered_df_temp.groupby('Year')['Revenue'].sum()
    if len(yearly_rev) >= 2:
        sorted_years = yearly_rev.sort_index()
        last_year_rev = sorted_years.iloc[-1]
        prev_year_rev = sorted_years.iloc[-2]
        yoy_growth = ((last_year_rev - prev_year_rev) / prev_year_rev * 100) if prev_year_rev > 0 else 0
    else:
        yoy_growth = 0

    # ── Automated Insight Cards ──
    col_i1, col_i2 = st.columns(2)
    with col_i1:
        if is_ar:
            st.markdown(f"""<div class='insight-card'>
                <h4>🥇 الوجهة الأعلى ربحية</h4>
                <p><b>{most_profitable_city}</b> — إجمالي الإيرادات: <b>{format_revenue(most_profitable_rev, lang)}</b></p>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class='insight-card'>
                <h4>🥇 Highest-Yield Destination</h4>
                <p><b>{most_profitable_city}</b> — Aggregate Revenue: <b>{format_revenue(most_profitable_rev, lang)}</b></p>
            </div>""", unsafe_allow_html=True)

    with col_i2:
        if is_ar:
            st.markdown(f"""<div class='insight-card'>
                <h4>📈 شريحة الزوار الأسرع نمواً</h4>
                <p><b>{top_growth_segment}</b> — إجمالي الضيوف: <b>{top_growth_count:,}</b></p>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class='insight-card'>
                <h4>📈 Fastest-Growing Visitor Segment</h4>
                <p><b>{top_growth_segment}</b> — Total Guest Volume: <b>{top_growth_count:,}</b></p>
            </div>""", unsafe_allow_html=True)

    col_i3, col_i4 = st.columns(2)
    with col_i3:
        if is_ar:
            st.markdown(f"""<div class='insight-card'>
                <h4>⚡ الوجهة الأعلى كفاءة إيرادية</h4>
                <p><b>{most_efficient_city}</b> — العائد لكل ضيف: <b>{format_revenue(rev_per_guest.max(), lang)}</b></p>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class='insight-card'>
                <h4>⚡ Highest Revenue-per-Guest Efficiency</h4>
                <p><b>{most_efficient_city}</b> — Yield per Guest: <b>{format_revenue(rev_per_guest.max(), lang)}</b></p>
            </div>""", unsafe_allow_html=True)

    with col_i4:
        if is_ar:
            st.markdown(f"""<div class='insight-card'>
                <h4>📅 شهر الذروة المحدد</h4>
                <p><b>{peak_month_name}</b> — أعلى تركيز للإيرادات في هذه الفترة</p>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class='insight-card'>
                <h4>📅 Identified Peak Revenue Period</h4>
                <p><b>{peak_month_name}</b> — Highest revenue concentration detected in this period</p>
            </div>""", unsafe_allow_html=True)


    # ──────────────────────────────────────────────────────────────────────
    # 3 EXECUTIVE AI RECOMMENDATIONS (Data-Driven)
    # ──────────────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    rec_title = "التوصيات التنفيذية — لوزارة السياحة والمستثمرين" if is_ar else "Executive Recommendations — Ministry of Tourism & Investors"
    st.markdown(f"<div class='section-header'>🎯 {rec_title}</div>", unsafe_allow_html=True)

    rtl_class = " rtl" if is_ar else ""

    # RECOMMENDATION 1: Capacity & Infrastructure
    if is_ar:
        r1_title = f"التوصية ١: توسيع البنية التحتية في {most_profitable_city}"
        r1_body = (
            f"تُظهر البيانات أن <b>{most_profitable_city}</b> تُسهم بأعلى حصة إيرادية بإجمالي "
            f"<b>{format_revenue(most_profitable_rev, lang)}</b>. نوصي بزيادة الطاقة الاستيعابية الفندقية "
            f"بنسبة 25% وتسريع مشاريع الضيافة الفاخرة لاستيعاب الطلب المتصاعد خلال مواسم الذروة، "
            f"خاصةً في فترة <b>{peak_month_name}</b> التي سجلت أعلى تركيز إيرادي."
        )
    else:
        r1_title = f"Recommendation 1: Infrastructure Capacity Expansion in {most_profitable_city}"
        r1_body = (
            f"Data indicates <b>{most_profitable_city}</b> commands the highest revenue share at "
            f"<b>{format_revenue(most_profitable_rev, lang)}</b>. We recommend a <b>25% increase in hospitality capacity</b> "
            f"and accelerated luxury development pipelines to absorb growing demand during peak seasonality, "
            f"particularly during <b>{peak_month_name}</b> which registered the highest revenue concentration."
        )

    st.markdown(f"""<div class='rec-card{rtl_class}'>
        <h4>🏗️ {r1_title}</h4>
        <p>{r1_body}</p>
    </div>""", unsafe_allow_html=True)

    # RECOMMENDATION 2: Visitor Segment Strategy
    intl_keywords = ["International", "دولي"]
    is_intl_top = top_growth_segment in intl_keywords

    if is_ar:
        if is_intl_top:
            r2_title = "التوصية ٢: تعزيز استراتيجية استقطاب الزوار الدوليين"
            r2_body = (
                f"تُشكّل شريحة <b>{top_growth_segment}</b> الفئة الأسرع نمواً بحجم <b>{top_growth_count:,}</b> ضيف. "
                f"نوصي بتكثيف حملات التسويق الرقمي في الأسواق المُصدّرة الرئيسية (أوروبا، شرق آسيا، أمريكا الشمالية)، "
                f"وتطوير برامج تأشيرات سياحية إلكترونية مُبسّطة، وإطلاق شراكات استراتيجية مع منصات السفر العالمية "
                f"لتعزيز الحضور التنافسي للمملكة كوجهة سياحية متميزة."
            )
        else:
            r2_title = "التوصية ٢: تعميق ولاء السوق المحلي والإقليمي"
            r2_body = (
                f"تُهيمن شريحة <b>{top_growth_segment}</b> على حجم الزوار بـ <b>{top_growth_count:,}</b> ضيف. "
                f"نوصي بإطلاق برامج ولاء ومكافآت متدرجة لتحفيز الحجوزات المتكررة، "
                f"وتصميم باقات عائلية حصرية مرتبطة بالمواسم السعودية والأعياد الوطنية، "
                f"مع التركيز على تفعيل السياحة الداخلية كركيزة اقتصادية مستدامة ضمن رؤية 2030."
            )
    else:
        if is_intl_top:
            r2_title = "Recommendation 2: International Visitor Acquisition Strategy"
            r2_body = (
                f"The <b>{top_growth_segment}</b> segment represents the fastest-growing category with "
                f"<b>{top_growth_count:,}</b> guests. We recommend intensifying digital marketing campaigns "
                f"in key source markets (Europe, East Asia, North America), streamlining e-Visa processing pipelines, "
                f"and establishing strategic partnerships with global OTAs to elevate Saudi Arabia's competitive "
                f"positioning as a premium tourism destination."
            )
        else:
            r2_title = "Recommendation 2: Domestic & Regional Market Loyalty Deepening"
            r2_body = (
                f"The <b>{top_growth_segment}</b> segment dominates guest volume at <b>{top_growth_count:,}</b> guests. "
                f"We recommend launching tiered loyalty and rewards programs to incentivize repeat bookings, "
                f"designing exclusive family packages aligned with Saudi Seasons and national holidays, "
                f"and prioritizing domestic tourism activation as a sustainable economic pillar under Vision 2030."
            )

    st.markdown(f"""<div class='rec-card{rtl_class}'>
        <h4>🌍 {r2_title}</h4>
        <p>{r2_body}</p>
    </div>""", unsafe_allow_html=True)

    # RECOMMENDATION 3: Revenue Optimization & Growth Forecast
    if is_ar:
        r3_title = "التوصية ٣: تحسين مزيج الإيرادات واستشراف النمو المستقبلي"
        yoy_text = f"بمعدل نمو سنوي مقداره <b>{yoy_growth:+.1f}%</b>" if yoy_growth != 0 else "مع استقرار نسبي في الأداء السنوي"
        r3_body = (
            f"تحقق <b>{most_efficient_city}</b> أعلى عائد لكل ضيف (<b>{format_revenue(rev_per_guest.max(), lang)}</b>)، "
            f"مما يعكس فعالية استراتيجية الباقات الفاخرة. {yoy_text}، "
            f"نوصي بتوسيع محفظة المنتجات السياحية ذات القيمة العالية (مخيمات صحراوية فاخرة، تجارب ثقافية حصرية) "
            f"في جميع الوجهات، مع تبني نماذج التسعير الديناميكي المدعومة بالذكاء الاصطناعي "
            f"لتعظيم الإيرادات خلال فترات الطلب المرتفع وتحسين معدلات الإشغال في الفترات الموسمية المنخفضة."
        )
    else:
        r3_title = "Recommendation 3: Revenue Mix Optimization & Growth Trajectory Forecast"
        yoy_text = f"with a year-over-year growth rate of <b>{yoy_growth:+.1f}%</b>" if yoy_growth != 0 else "with stable year-over-year performance"
        r3_body = (
            f"<b>{most_efficient_city}</b> achieves the highest revenue-per-guest yield "
            f"(<b>{format_revenue(rev_per_guest.max(), lang)}</b>), reflecting effective premium package strategies. "
            f"Operating {yoy_text}, we recommend expanding high-value tourism products "
            f"(luxury desert camps, exclusive cultural experiences) across all destinations, "
            f"while adopting AI-driven dynamic pricing models to maximize revenue during peak demand windows "
            f"and improve occupancy rates during seasonal troughs."
        )

    st.markdown(f"""<div class='rec-card{rtl_class}'>
        <h4>💰 {r3_title}</h4>
        <p>{r3_body}</p>
    </div>""", unsafe_allow_html=True)

else:
    if is_ar:
        st.warning("⚠️ لا تتوفر بيانات كافية لتوليد التحليلات الاستراتيجية. يُرجى تعديل معايير التصفية.")
    else:
        st.warning("⚠️ Insufficient data to generate strategic analytics. Please adjust filter parameters.")


# ──────────────────────────────────────────────────────────────────────────────
# DEVELOPER BRANDING — CENTERED FOOTER
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("<div class='premium-divider'></div>", unsafe_allow_html=True)

if is_ar:
    st.markdown("""
        <div class='dev-footer'>
            <div class='dev-name'>محمد عايض المطيري</div>
            <div class='dev-name' style='font-size:1.1rem;'>Mohammed Ayed Al-Mutairi</div>
            <div class='dev-title'>MIS Graduate | Data Analytics Specialist</div>
            <div class='dev-title' style='font-size:0.9rem;'>خريج نظم المعلومات الإدارية | أخصائي تحليل البيانات</div>
            <div class='dev-location'>تم التطوير من كيب تاون، جنوب أفريقيا 🇿🇦</div>
        </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <div class='dev-footer'>
            <div class='dev-name'>Mohammed Ayed Al-Mutairi</div>
            <div class='dev-title'>MIS Graduate | Data Analytics Specialist</div>
            <div class='dev-location'>Developed from Cape Town, South Africa 🇿🇦</div>
        </div>
    """, unsafe_allow_html=True)
