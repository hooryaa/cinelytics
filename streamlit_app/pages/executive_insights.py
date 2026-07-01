import streamlit as st
from datetime import datetime
from typing import List

from analytics.engine.engine import Engine
from analytics.services.insight_service import InsightService
from analytics.analyzers.revenue import RevenueAnalyzer
from analytics.analyzers.correlations import CorrelationAnalyzer
from analytics.analyzers.anomalies import AnomalyAnalyzer
from analytics.analyzers.quality import DataQualityAnalyzer
from analytics.analyzers.trends import TrendAnalyzer
from analytics.analyzers.ratings import RatingsAnalyzer
from analytics.analyzers.genres import GenresAnalyzer
from analytics.analyzers.studios import StudiosAnalyzer
from analytics.analyzers.directors import DirectorsAnalyzer
from database.repository import PostgresRepository
from psycopg2 import OperationalError
from streamlit_app.data import DatabaseQueryError, DatabaseUnavailableError


@st.cache_data(ttl=60)
def generate_report():
    repo = PostgresRepository()
    analyzers = [
        DataQualityAnalyzer(),
        RevenueAnalyzer(),
        StudiosAnalyzer(),
        DirectorsAnalyzer(),
        GenresAnalyzer(),
        RatingsAnalyzer(),
        TrendAnalyzer(),
        CorrelationAnalyzer(),
        AnomalyAnalyzer(),
    ]
    engine = Engine(analyzers)
    service = InsightService(engine)
    try:
        return service.run(repo)
    except OperationalError as exc:
        raise DatabaseUnavailableError(
            'Unable to connect to the PostgreSQL database. '
            'Verify that the database is reachable and that POSTGRES_HOST / DATABASE_URL are correct.'
        ) from exc


def _kpi_card(label: str, value: str, delta: str | None = None):
    st.markdown(
        f"""
        <div class="exec-brief">
          <div style='display:flex;justify-content:space-between;align-items:center;'>
            <div>
              <div class='metric-label'>{label}</div>
              <div class='kpi'>{value}</div>
            </div>
            <div style='text-align:right'>
              <div style='color:var(--muted);font-size:0.9rem'>{delta or ''}</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_executive_insights() -> None:
    st.title("Executive Insights — Executive Brief")
    st.write("A cinematic analytics experience: crisp storytelling, progressive disclosure, and evidence-first insights.")

    if "exec_theme" not in st.session_state:
        st.session_state.exec_theme = "dark"

    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("Regenerate report"):
            st.cache_data.clear()
        st.markdown("---")
        st.checkbox("Dark Theme", value=True, key="_dummy_dark")

    try:
        report = generate_report()
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        st.error(str(exc))
        return

    # Executive brief header
    st.markdown("<div style='display:flex;gap:1rem'>", unsafe_allow_html=True)
    try:
        total_insights = len(report.insights)
        kpi_cols = st.columns(3)
        with kpi_cols[0]:
            _kpi_card("Insights generated", str(total_insights), delta=f"as of {datetime.utcnow().isoformat(timespec='minutes')} UTC")
        with kpi_cols[1]:
            critical = sum(1 for i in report.insights if getattr(i, 'severity', '') in ("CRITICAL", "ANOMALY"))
            _kpi_card("Critical / Anomalies", str(critical))
        with kpi_cols[2]:
            opportunities = sum(1 for i in report.insights if getattr(i, 'severity', '') == "OPPORTUNITY")
            _kpi_card("Opportunities", str(opportunities))
    finally:
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    # Filters and search
    filter_col1, filter_col2 = st.columns([3, 1])
    with filter_col1:
        query = st.text_input("Search insights", value="")
        severity_filter = st.multiselect("Severity", options=["INFO", "SUCCESS", "OPPORTUNITY", "WARNING", "CRITICAL", "ANOMALY"], default=["INFO", "SUCCESS", "OPPORTUNITY", "WARNING", "CRITICAL", "ANOMALY"])
    with filter_col2:
        min_conf = st.slider("Min confidence", 0.0, 1.0, 0.0, step=0.05)

    # Present insights with progressive disclosure and interactive evidence
    insights: List = report.insights
    # apply filters
    insights = [i for i in insights if i.severity in severity_filter and i.confidence_score >= min_conf]
    if query:
        insights = [i for i in insights if query.lower() in i.title.lower() or query.lower() in i.description.lower()]

    if not insights:
        st.info("No insights match the current filters.")
        return

    for ins in insights:
        with st.container():
            st.markdown(f"<div class='insight-card'>", unsafe_allow_html=True)
            left, right = st.columns([5, 1])
            with left:
                st.markdown(f"<div class='insight-title'>{ins.title} <span class='badge {ins.severity}'>{ins.severity}</span></div>", unsafe_allow_html=True)
                st.markdown(f"<div style='color:var(--muted);margin-top:0.5rem'>{ins.category} • Confidence: {round(ins.confidence_score*100,1)}%</div>", unsafe_allow_html=True)
                st.write(ins.description)
                if st.button(f"Show Evidence — {ins.id}"):
                    # reveal supporting evidence progressively
                    st.markdown("**Why it matters**")
                    st.write(ins.why_it_matters)
                    if ins.supporting_metrics:
                        st.markdown("**Supporting metrics**")
                        st.json(ins.supporting_metrics)
                    if ins.sql_reference:
                        if st.checkbox("Show SQL for traceability", key=f"sql_{ins.id}"):
                            st.code(ins.sql_reference, language="sql")
                    # small visualizations where possible
                    if ins.supporting_metrics and isinstance(ins.supporting_metrics, dict):
                        # try show top-n mapping if present
                        if "top_genres" in ins.supporting_metrics:
                            try:
                                import pandas as _pd
                                data = ins.supporting_metrics["top_genres"]
                                s = _pd.Series(data)
                                st.bar_chart(s)
                            except Exception:
                                pass
            with right:
                st.markdown(f"<div style='text-align:right;color:var(--muted)'>Generated: {ins.generated_at}</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

