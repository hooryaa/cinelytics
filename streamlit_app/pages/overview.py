from __future__ import annotations

import streamlit as st

from streamlit_app.data import (
    DatabaseQueryError,
    DatabaseUnavailableError,
    get_latest_pipeline_run,
    get_overview_metrics,
    get_budget_vs_revenue,
    get_revenue_by_genre,
    get_revenue_by_year,
    get_runtime_distribution,
    get_studio_metrics,
)
from streamlit_app.style import inject_style
from streamlit_app.utils import format_currency, format_percent, import_optional, render_empty_state

px = import_optional('plotly.express')


def show_overview() -> None:
    inject_style()
    st.title('Executive Overview')
    st.markdown('A live operations dashboard for movie analytics, revenue performance, and pipeline health.')

    try:
        metrics = get_overview_metrics()
        latest_run = get_latest_pipeline_run() or {}

        col1, col2, col3 = st.columns(3)
        col1.metric('Movies Processed', metrics['movie_count'])
        col2.metric('Average Revenue', format_currency(metrics['avg_revenue']))
        col3.metric('Average ROI', format_percent(metrics['avg_roi']))

        col4, col5, col6 = st.columns(3)
        col4.metric('Most Profitable Genre', metrics['most_profitable_genre'])
        col5.metric('Highest Grossing Studio', metrics['top_studio'])
        col6.metric('Highest Rated Movie', metrics['highest_rated_movie'])

        health_text = 'Healthy' if latest_run.get('status') == 'completed' else 'Attention needed'
        st.markdown(f'### Pipeline Health — {health_text}')
        health_cols = st.columns(4)
        health_cols[0].metric('Latest Status', latest_run.get('status', 'N/A'))
        health_cols[1].metric('Last Run', latest_run.get('started_at', 'N/A'))
        health_cols[2].metric('Extracted', latest_run.get('records_extracted', 0))
        health_cols[3].metric('Loaded', latest_run.get('records_loaded', 0))

        with st.expander('Latest pipeline details'):
            st.json({
                'pipeline_run_id': latest_run.get('pipeline_run_id'),
                'duration_seconds': latest_run.get('duration_seconds'),
                'records_rejected': latest_run.get('records_rejected'),
                'error_message': latest_run.get('error_message'),
            })

        revenue_by_genre = get_revenue_by_genre()
        if px is None:
            st.warning('The `plotly` package is not installed, so interactive charts are disabled. Install `plotly` and restart the app.')
            budget_vs_revenue = get_budget_vs_revenue()
            revenue_by_year = get_revenue_by_year()
            studio_metrics = get_studio_metrics()
            runtime_distribution = get_runtime_distribution()
            return

        if not revenue_by_genre.empty:
            fig = px.bar(
                revenue_by_genre,
                x='genre',
                y='total_revenue',
                color='avg_roi',
                labels={'genre': 'Genre', 'total_revenue': 'Revenue', 'avg_roi': 'Average ROI'},
                title='Revenue by Genre',
            )
            st.plotly_chart(fig, use_container_width=True)

        chart_cols = st.columns(2)
        budget_vs_revenue = get_budget_vs_revenue()
        if not budget_vs_revenue.empty:
            scatter = px.scatter(
                budget_vs_revenue,
                x='budget',
                y='revenue',
                color='release_year',
                hover_name='title',
                title='Budget vs Revenue',
                labels={'budget': 'Budget', 'revenue': 'Revenue', 'release_year': 'Release Year'},
            )
            chart_cols[0].plotly_chart(scatter, use_container_width=True)

        revenue_by_year = get_revenue_by_year()
        if not revenue_by_year.empty:
            line = px.line(
                revenue_by_year,
                x='release_year',
                y='total_revenue',
                title='Revenue by Release Year',
                labels={'release_year': 'Release Year', 'total_revenue': 'Total Revenue'},
            )
            chart_cols[1].plotly_chart(line, use_container_width=True)

        studio_metrics = get_studio_metrics()
        if not studio_metrics.empty:
            fig = px.bar(
                studio_metrics.head(8),
                x='studio',
                y='total_revenue',
                title='Top Studios by Revenue',
                labels={'studio': 'Studio', 'total_revenue': 'Revenue'},
            )
            st.plotly_chart(fig, use_container_width=True)

        runtime_distribution = get_runtime_distribution()
        if not runtime_distribution.empty:
            hist = px.histogram(
                runtime_distribution,
                x='runtime',
                nbins=20,
                title='Runtime Distribution',
                labels={'runtime': 'Runtime (minutes)'},
            )
            st.plotly_chart(hist, use_container_width=True)
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return
