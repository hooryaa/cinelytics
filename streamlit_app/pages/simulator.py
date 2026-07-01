from __future__ import annotations

import streamlit as st

from streamlit_app.data import DatabaseQueryError, DatabaseUnavailableError, get_genre_intelligence_data, get_operator_options
from streamlit_app.style import inject_style
from streamlit_app.utils import format_currency, format_percent, import_optional, render_empty_state

px = import_optional('plotly.express')


def show_genre_intelligence() -> None:
    inject_style()
    st.title('Genre Intelligence')
    st.markdown('Explore genre-level profitability, budget allocation, and ROI trends for movie investment decisions.')

    try:
        options = get_operator_options()
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return

    if not options['years']:
        render_empty_state('No genre data is available yet. Run the ingestion pipeline first.')
        return

    selected_years = st.multiselect('Release years', options['years'], default=options['years'][-5:])
    selected_languages = st.multiselect('Languages', options['languages'], default=options['languages'][:4])
    selected_studios = st.multiselect('Studios', options['studios'], default=options['studios'][:4])
    runtime_min, runtime_max = st.slider('Runtime range', 70, 240, (90, 150))

    try:
        data = get_genre_intelligence_data(
            years=selected_years or None,
            languages=selected_languages or None,
            studios=selected_studios or None,
            runtime_min=runtime_min,
            runtime_max=runtime_max,
        )
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return

    if data.empty:
        render_empty_state('No genre data matches the selected filters.')
        return

    if px is None:
        st.warning('The `plotly` package is not installed, so visualizations are unavailable.')
        return

    top_cols = st.columns(3)
    top_cols[0].metric('Genres', len(data))
    top_cols[1].metric('Average Budget', format_currency(float(data['avg_budget'].mean() or 0)))
    top_cols[2].metric('Average ROI', format_percent(float(data['avg_roi'].mean() or 0)))

    fig = px.bar(
        data.sort_values('avg_roi', ascending=False),
        x='genre',
        y='avg_roi',
        title='Genre ROI Comparison',
        labels={'genre': 'Genre', 'avg_roi': 'Average ROI'},
    )
    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.scatter(
        data,
        x='avg_budget',
        y='avg_revenue',
        size='movie_count',
        color='avg_roi',
        hover_name='genre',
        title='Genre Revenue vs Budget',
        labels={'avg_budget': 'Average Budget', 'avg_revenue': 'Average Revenue'},
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown('### Genre summary')
    st.dataframe(data.sort_values('avg_roi', ascending=False).reset_index(drop=True))
