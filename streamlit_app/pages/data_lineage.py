from __future__ import annotations

import streamlit as st

from streamlit_app.data import DatabaseQueryError, DatabaseUnavailableError, fetch_df, get_latest_pipeline_run
from streamlit_app.style import inject_style
from streamlit_app.utils import render_empty_state


def show_data_lineage() -> None:
    inject_style()
    st.title('Data Lineage')
    st.markdown('A live view of the ingestion architecture and the current stage status for CINELYTICS.')

    try:
        latest_run = get_latest_pipeline_run()
        if not latest_run:
            render_empty_state('No pipeline metadata exists yet. Run the ingestion pipeline first.')
            return

        bronze_count = fetch_df('SELECT COUNT(*) AS count FROM raw.movies').iloc[0]['count']
        silver_count = fetch_df('SELECT COUNT(*) AS count FROM staging.movies').iloc[0]['count']

        st.markdown('### Current status')
        st.markdown(f'- **TMDB API** → _source ingestion_')
        st.markdown(f'- **Bronze** → raw JSON payloads: **{int(bronze_count)} records**')
        st.markdown(f'- **Silver** → cleaned staging entities: **{int(silver_count)} records**')
        st.markdown(f'- **Gold** → analytics marts: _not built yet_')
        st.markdown(f'- **Streamlit** → product layer: **executive insights and prediction app**')

        st.markdown('### Pipeline status')
        st.write(
            f"Latest run `{latest_run.get('pipeline_run_id')}` completed at `{latest_run.get('completed_at')}` with status `{latest_run.get('status')}`. "
            f"{int(latest_run.get('records_loaded', 0))} records loaded and {int(latest_run.get('records_rejected', 0))} rejected."
        )

        st.markdown('### Data flow')
        st.markdown(
            'TMDB API → Bronze (raw JSON) → Silver (cleaned staging) → Streamlit analytics product / eventual Gold mart layers'
        )
        st.info('The current Streamlit MVP consumes live staging and audit data directly from PostgreSQL.')
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return
