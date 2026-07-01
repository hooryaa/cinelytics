from __future__ import annotations

import streamlit as st

from streamlit_app.data import DatabaseQueryError, DatabaseUnavailableError, fetch_df, get_latest_pipeline_run
from streamlit_app.style import inject_style
from streamlit_app.utils import format_currency, format_percent, import_optional, render_empty_state

px = import_optional('plotly.express')


def show_pipeline_health() -> None:
    inject_style()
    st.title('Pipeline Health')
    st.markdown('Operational dashboard for ingestion status, load health, and table coverage.')

    try:
        latest_run = get_latest_pipeline_run()
        if not latest_run:
            render_empty_state('No pipeline metadata exists yet. Run the ingestion pipeline first.')
            return

        status = latest_run.get('status', 'unknown').upper()

        st.markdown(f'### Latest run status: **{status}**')

        metrics = st.columns(4)
        metrics[0].metric('Last run', latest_run.get('started_at'))
        metrics[1].metric('Duration (s)', latest_run.get('duration_seconds') or 0)
        metrics[2].metric('Extracted', latest_run.get('records_extracted') or 0)
        metrics[3].metric('Loaded', latest_run.get('records_loaded') or 0)

        bronze_count = fetch_df('SELECT COUNT(*) AS count FROM raw.movies').iloc[0]['count']
        silver_count = fetch_df('SELECT COUNT(*) AS count FROM staging.movies').iloc[0]['count']
        st.markdown('### Data freshness')
        freshness_cols = st.columns(3)
        freshness_cols[0].metric('Bronze records', int(bronze_count))
        freshness_cols[1].metric('Silver records', int(silver_count))
        freshness_cols[2].metric('Rejected records', latest_run.get('records_rejected', 0))

        api_metrics = fetch_df('SELECT source_system, COUNT(*) AS calls, AVG(response_time_ms) AS avg_ms FROM audit.api_request_metrics GROUP BY source_system ORDER BY calls DESC')
        if not api_metrics.empty:
            st.markdown('### API call summary')
            st.dataframe(api_metrics)

        history = fetch_df('SELECT started_at, duration_seconds, records_loaded, status FROM audit.pipeline_runs ORDER BY started_at DESC LIMIT 10')
        if px is None:
            st.warning('The `plotly` package is not installed, so the pipeline run chart is disabled.')
            return

        if not history.empty:
            fig = px.bar(
                history,
                x='started_at',
                y='duration_seconds',
                color='status',
                title='Recent pipeline run durations',
                labels={'started_at': 'Started at', 'duration_seconds': 'Duration (s)'},
            )
            st.plotly_chart(fig, use_container_width=True)
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return
