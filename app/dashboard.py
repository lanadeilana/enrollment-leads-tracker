"""
Enrollment Leads Tracker — Streamlit Dashboard
Tracks cumulative lead curves, goal progress, and pipeline breakdown by course.
Uses synthetic data by default; replace with your real daily base file to use in production.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
import os

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Enrollment Leads Tracker",
    page_icon="📈",
    layout="wide",
)

# ── Constants ─────────────────────────────────────────────────────────────────
CAMP_START = date(2026, 3, 2)
CAMP_END   = date(2026, 7, 17)
TODAY      = date.today()

STATUS_EXCLUIR   = ["Desistente", "Inativo"]
STATUS_INSCRITOS = ["Inscrição Confirmada", "Inscrição Confirmada Pendente Bolsa"]

METAS_COM = {
    "ADMINISTRAÇÃO":            2384,
    "CIÊNCIAS ECONÔMICAS":      1906,
    "DIREITO":                   977,
    "CIÊNCIA DA COMPUTAÇÃO":     667,
    "ENGENHARIA DE COMPUTAÇÃO":  462,
    "ENGENHARIA DE PRODUÇÃO":    397,
    "ENGENHARIA MECATRÔNICA":    242,
    "ENGENHARIA MECÂNICA":       285,
}

CURSO_LABELS = {
    "ADMINISTRAÇÃO":            "ADM",
    "CIÊNCIAS ECONÔMICAS":      "ECON",
    "DIREITO":                  "DIREITO",
    "CIÊNCIA DA COMPUTAÇÃO":    "CCOMP",
    "ENGENHARIA DE COMPUTAÇÃO": "ENG COMP",
    "ENGENHARIA DE PRODUÇÃO":   "ENG PROD",
    "ENGENHARIA MECATRÔNICA":   "MECAT",
    "ENGENHARIA MECÂNICA":      "ENG MEC",
}

COLORS = px.colors.qualitative.Bold

# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data(filepath: str) -> pd.DataFrame:
    """Load and clean the daily base file."""
    df = pd.read_excel(filepath, sheet_name="Graduacao_Inscricoes", skiprows=4)
    df["date"] = pd.to_datetime(df["Data Inscricao"]).dt.normalize()
    df = df[
        df["Curso Nome"].notna() &
        (df["date"] >= pd.Timestamp(CAMP_START)) &
        (df["date"] <= pd.Timestamp(TODAY))
    ].copy()
    df = df[~df["Status"].isin(STATUS_EXCLUIR)].copy()
    return df


@st.cache_data
def load_synthetic() -> pd.DataFrame:
    """Load bundled synthetic data for demo / portfolio use."""
    sample_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample", "base_diaria_SYNTHETIC.xlsx")
    if os.path.exists(sample_path):
        return load_data(sample_path)
    # fallback: generate on the fly
    return _generate_synthetic()


def _generate_synthetic() -> pd.DataFrame:
    np.random.seed(42)
    CURSO_VOLUME = {
        "ADMINISTRAÇÃO": 2200, "CIÊNCIAS ECONÔMICAS": 1700, "DIREITO": 850,
        "CIÊNCIA DA COMPUTAÇÃO": 580, "ENGENHARIA DE COMPUTAÇÃO": 420,
        "ENGENHARIA DE PRODUÇÃO": 360, "ENGENHARIA MECATRÔNICA": 220, "ENGENHARIA MECÂNICA": 250,
    }
    STATUS_OPTIONS = [
        "Preenchimento completo", "Preenchimento Completo Pendente Bolsa",
        "Incompleto", "Aguardando confirmação de pagamento",
        "Inscrição Confirmada", "Inscrição Confirmada Pendente Bolsa",
    ]
    STATUS_WEIGHTS = [0.30, 0.06, 0.22, 0.06, 0.28, 0.08]
    total_days = (CAMP_END - CAMP_START).days
    rows = []
    for curso, total in CURSO_VOLUME.items():
        for _ in range(total):
            day_offset = int(np.random.beta(1.5, 4) * total_days)
            reg_date = CAMP_START + timedelta(days=day_offset)
            treineiro = "Sim" if np.random.random() < 0.25 else "Nao"
            status = np.random.choice(STATUS_OPTIONS, p=STATUS_WEIGHTS)
            rows.append({"Data Inscricao": reg_date, "Curso Nome": curso,
                         "Treineiro": treineiro, "Status": status, "CPF": None})
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["Data Inscricao"])
    df = df[df["date"] <= pd.Timestamp(TODAY)].copy()
    return df


# ── Helpers ───────────────────────────────────────────────────────────────────
def build_cumulative(df: pd.DataFrame, curso: str | None = None, treineiro: str | None = None) -> pd.Series:
    sub = df.copy()
    if curso:     sub = sub[sub["Curso Nome"] == curso]
    if treineiro: sub = sub[sub["Treineiro"] == treineiro]
    full_range = pd.date_range(CAMP_START.isoformat(), TODAY.isoformat())
    daily = sub.groupby("date").size().reindex(full_range, fill_value=0)
    return daily.cumsum()


def pct_color(pct: float) -> str:
    if pct >= 75: return "🟢"
    if pct >= 60: return "🟡"
    return "🔴"


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Settings")
    data_source = st.radio("Data source", ["Synthetic (demo)", "Upload real file"])

    if data_source == "Upload real file":
        uploaded = st.file_uploader("Upload daily base (.xlsx)", type=["xlsx"])
        if uploaded:
            df = load_data(uploaded)
            st.success(f"Loaded {len(df):,} records")
        else:
            st.info("Upload your daily base file to use real data.")
            df = load_synthetic()
    else:
        df = load_synthetic()
        st.info("Using synthetic data. Safe for demos and portfolio.")

    treineiro_filter = st.selectbox("Treineiros", ["All (COM)", "Without (SEM)"])
    trein_val = None if treineiro_filter == "All (COM)" else "Nao"

    cursos_all = list(METAS_COM.keys())
    selected_cursos = st.multiselect("Filter courses", cursos_all, default=cursos_all)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📈 Enrollment Leads Tracker")
col_info1, col_info2, col_info3 = st.columns(3)
col_info1.caption(f"Campaign: {CAMP_START.strftime('%d %b')} → {CAMP_END.strftime('%d %b %Y')}")
days_in  = (TODAY - CAMP_START).days
days_left = (CAMP_END - TODAY).days
col_info2.caption(f"Day {days_in} of campaign · {days_left} days remaining")
col_info3.caption(f"Data: {'⚠️ synthetic' if data_source == 'Synthetic (demo)' else '✅ real'}")

st.divider()

# ── KPI cards ─────────────────────────────────────────────────────────────────
df_sel = df[df["Curso Nome"].isin(selected_cursos)]
total_leads     = len(df_sel)
total_inscritos = len(df_sel[df_sel["Status"].isin(STATUS_INSCRITOS)])
total_meta      = sum(METAS_COM[c] for c in selected_cursos)
conv_rate       = total_inscritos / total_leads * 100 if total_leads > 0 else 0
goal_pct        = total_leads / total_meta * 100 if total_meta > 0 else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total leads", f"{total_leads:,}")
k2.metric("Confirmed enrollments", f"{total_inscritos:,}")
k3.metric("Conversion rate", f"{conv_rate:.1f}%")
k4.metric("Goal progress", f"{goal_pct:.1f}%")

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📈 Lead curves", "🎯 Goal progress", "🔄 Pipeline breakdown"])

# ── Tab 1: Lead curves ────────────────────────────────────────────────────────
with tab1:
    fig = go.Figure()
    for i, curso in enumerate(selected_cursos):
        cum = build_cumulative(df, curso=curso, treineiro=trein_val)
        short = CURSO_LABELS.get(curso, curso)
        fig.add_trace(go.Scatter(
            x=cum.index, y=cum.values,
            mode="lines", name=short,
            line=dict(color=COLORS[i % len(COLORS)], width=2),
        ))
    fig.update_layout(
        height=380, margin=dict(l=0, r=0, t=8, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        xaxis_title="Date", yaxis_title="Cumulative leads",
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 2: Goal progress ──────────────────────────────────────────────────────
with tab2:
    rows_goal = []
    for curso in selected_cursos:
        sub = df[df["Curso Nome"] == curso]
        if trein_val: sub = sub[sub["Treineiro"] == trein_val]
        leads = len(sub)
        inscritos = len(sub[sub["Status"].isin(STATUS_INSCRITOS)])
        meta = METAS_COM[curso]
        pct = leads / meta * 100
        rows_goal.append({
            "Course": CURSO_LABELS.get(curso, curso),
            "Leads": leads,
            "Enrolled": inscritos,
            "Goal": meta,
            "Progress %": round(pct, 1),
            " ": pct_color(pct),
        })
    goal_df = pd.DataFrame(rows_goal).sort_values("Progress %", ascending=False)

    fig_bar = px.bar(
        goal_df, x="Course", y="Leads",
        color="Progress %", color_continuous_scale=["#E24B4A", "#EF9F27", "#1D9E75"],
        range_color=[50, 100], height=300,
        labels={"Leads": "Leads so far"},
    )
    fig_bar.add_scatter(
        x=goal_df["Course"], y=goal_df["Goal"],
        mode="markers", marker=dict(symbol="line-ew", size=12, color="black", line_width=2),
        name="Goal",
    )
    fig_bar.update_layout(margin=dict(l=0, r=0, t=8, b=0), hovermode="x unified")
    st.plotly_chart(fig_bar, use_container_width=True)

    st.dataframe(
        goal_df[["Course","Leads","Enrolled","Goal","Progress %"," "]],
        use_container_width=True, hide_index=True,
    )

# ── Tab 3: Pipeline breakdown ─────────────────────────────────────────────────
with tab3:
    status_order = [
        "Incompleto",
        "Preenchimento completo",
        "Preenchimento Completo Pendente Bolsa",
        "Aguardando confirmação de pagamento",
        "Inscrição Confirmada Pendente Bolsa",
        "Inscrição Confirmada",
    ]
    pipe_rows = []
    for curso in selected_cursos:
        sub = df[df["Curso Nome"] == curso]
        if trein_val: sub = sub[sub["Treineiro"] == trein_val]
        for s in status_order:
            n = (sub["Status"] == s).sum()
            pipe_rows.append({"Course": CURSO_LABELS.get(curso, curso), "Status": s, "Count": int(n)})
    pipe_df = pd.DataFrame(pipe_rows)

    fig_pipe = px.bar(
        pipe_df, x="Course", y="Count", color="Status",
        height=360,
        color_discrete_sequence=["#E24B4A","#378ADD","#85B7EB","#EF9F27","#9FE1CB","#1D9E75"],
        category_orders={"Status": status_order},
    )
    fig_pipe.update_layout(
        margin=dict(l=0, r=0, t=8, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )
    st.plotly_chart(fig_pipe, use_container_width=True)

st.divider()
st.caption("Built with Python · Streamlit · Plotly · synthetic data safe for public portfolio")
