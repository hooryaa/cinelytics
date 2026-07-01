from __future__ import annotations

import streamlit as st

from streamlit_app.data import DatabaseQueryError, DatabaseUnavailableError, get_operator_options, get_studio_explorer_data
from streamlit_app.style import inject_style
from streamlit_app.utils import format_currency, format_percent, import_optional, render_empty_state

px = import_optional('plotly.express')


def show_studio_explorer() -> None:
    inject_style()
    st.title('Studio Explorer')
    st.markdown('Analyze studio performance, revenue, ROI, and movie volume with interactive filters.')

    try:
        options = get_operator_options()
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return

    if not options['studios']:
        render_empty_state('No studio data is available yet. Run the ingestion pipeline first.')
        return

    selected_studios = st.multiselect('Select studios', options['studios'], default=options['studios'][:5])
    selected_years = st.multiselect('Select release years', options['years'], default=options['years'][-3:])
    selected_languages = st.multiselect('Select languages', options['languages'], default=options['languages'][:3])

    try:
        data = get_studio_explorer_data(studios=selected_studios or None, years=selected_years or None, languages=selected_languages or None)
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return

    if data.empty:
        render_empty_state('No studio records match the selected filters.')
        return

    top_cols = st.columns(3)
    total_revenue = int(data['total_revenue'].sum() or 0)
    top_cols[0].metric('Filtered Revenue', format_currency(total_revenue))
    top_cols[1].metric('Studios', len(data))
    top_cols[2].metric('Average ROI', format_percent(float(data['avg_roi'].mean() or 0)))

    st.markdown('### Studio performance')
    st.dataframe(data[['studio', 'movie_count', 'total_revenue', 'avg_roi', 'avg_rating']].sort_values('total_revenue', ascending=False).reset_index(drop=True))

    if px is None:
        st.warning('The `plotly` package is not installed, so the visualization chart is unavailable.')
        return

    fig = px.bar(
        data.sort_values('total_revenue', ascending=False).head(12),
        x='studio',
        y='total_revenue',
        color='avg_roi',
        title='Top Studio Revenue',
        labels={'studio': 'Studio', 'total_revenue': 'Revenue', 'avg_roi': 'Average ROI'},
    )
    st.plotly_chart(fig, use_container_width=True)

    scatter = px.scatter(
        data,
        x='movie_count',
        y='avg_roi',
        size='total_revenue',
        hover_name='studio',
        title='ROI vs Movie Volume',
        labels={'movie_count': 'Number of Movies', 'avg_roi': 'Average ROI'},
    )
    st.plotly_chart(scatter, use_container_width=True)
