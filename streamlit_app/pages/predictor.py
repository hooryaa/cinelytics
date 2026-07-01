from __future__ import annotations

import streamlit as st

from streamlit_app.ml import MovieSuccessModel, build_predict_payload
from streamlit_app.style import inject_style
from streamlit_app.utils import format_currency, format_percent, import_optional, render_empty_state

px = import_optional('plotly.express')

GENRES = ['Action', 'Comedy', 'Drama', 'Horror', 'Sci-Fi', 'Romance', 'Thriller', 'Adventure']
LANGUAGES = ['en', 'fr', 'es', 'de', 'it', 'ja', 'ko', 'pt']


def show_predictor() -> None:
    inject_style()
    st.title('Movie Success Predictor')
    st.markdown('Use studio-grade inputs to score a movie concept and explore explainable model outputs.')

    try:
        model = MovieSuccessModel()
    except FileNotFoundError as exc:
        render_empty_state(str(exc))
        return

    with st.form('predict_form'):
        col1, col2 = st.columns(2)
        budget = col1.number_input('Production Budget (USD)', min_value=100_000, value=30_000_000, step=100_000)
        genre = col1.selectbox('Genre', GENRES)
        runtime = col1.slider('Runtime (minutes)', 70, 240, value=110)
        release_month = col1.selectbox('Release Month', list(range(1, 13)))
        original_language = col2.selectbox('Original Language', LANGUAGES, index=0)
        popularity = col2.slider('TMDB Popularity', 0.0, 100.0, value=25.0)
        vote_average = col2.slider('Vote Average', 0.0, 10.0, value=6.5)
        director_popularity = col2.slider('Director Popularity (proxy)', 0.0, 100.0, value=50.0)
        submitted = st.form_submit_button('Predict movie success')

    if not submitted:
        st.info('Complete the form and click Predict to score the movie.')
        return

    payload = build_predict_payload(
        budget=budget,
        genre=genre,
        runtime=runtime,
        release_month=release_month,
        original_language=original_language,
        popularity=popularity,
        vote_average=vote_average,
        director_popularity=director_popularity,
    )

    if px is None:
        render_empty_state('The movie success predictor requires the `plotly` package for chart rendering. Install `plotly` to enable this page.')
        return

    with st.spinner('Scoring movie...'):
        result = model.predict(payload)

    metric_cols = st.columns(4)
    metric_cols[0].metric('Predicted Revenue', format_currency(result['predicted_revenue']))
    metric_cols[1].metric('Predicted ROI', format_percent(result['predicted_roi']))
    metric_cols[2].metric('Success Probability', format_percent(result['success_probability']))
    metric_cols[3].metric('Revenue Category', result['revenue_category'])

    st.markdown('### Explainable AI Insights')
    shap_items = sorted(result['shap_values'].items(), key=lambda item: item[1], reverse=True)
    shap_df = {
        'feature': [item[0] for item in shap_items],
        'impact': [item[1] for item in shap_items],
    }
    fig = px.bar(
        shap_df,
        x='impact',
        y='feature',
        orientation='h',
        title='Feature impact on the revenue prediction',
        labels={'impact': 'SHAP impact', 'feature': 'Feature'},
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('### Model explanation')
    st.write(result['explanation'])

    with st.expander('Raw feature contributions'):
        for feature, value in shap_items:
            st.write(f'**{feature}** : {value:+.2f}')
