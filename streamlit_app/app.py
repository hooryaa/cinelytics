import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from streamlit_app.pages.data_lineage import show_data_lineage
from streamlit_app.pages.network import show_network
from streamlit_app.pages.overview import show_overview
from streamlit_app.pages.pipeline_health import show_pipeline_health
from streamlit_app.pages.predictor import show_predictor
from streamlit_app.pages.simulator import show_genre_intelligence
from streamlit_app.pages.explorer import show_studio_explorer
from streamlit_app.style import inject_style
from streamlit_app.pages.executive_insights import show_executive_insights

def main():
    st.set_page_config(
        page_title='Cinelytics',
        page_icon='🎬',
        layout='wide',
    )

    inject_style()

    st.sidebar.title('CINELYTICS')
    st.sidebar.markdown('**Movie analytics platform with product-grade prediction and operational insights.**')
    page = st.sidebar.radio(
        'Navigate',
        [
            'Executive Overview',
            'Executive Insights',
            'Movie Success Predictor',
            'Studio Explorer',
            'Genre Intelligence',
            'Collaboration Network',
            'Pipeline Health',
            'Data Lineage',
        ],
    )

    if page == 'Executive Overview':
        show_overview()
    elif page == 'Executive Insights':
        show_executive_insights()
    elif page == 'Movie Success Predictor':
        show_predictor()
    elif page == 'Studio Explorer':
        show_studio_explorer()
    elif page == 'Genre Intelligence':
        show_genre_intelligence()
    elif page == 'Collaboration Network':
        show_network()
    elif page == 'Pipeline Health':
        show_pipeline_health()
    elif page == 'Data Lineage':
        show_data_lineage()
    else:
        st.error('Page not found')


if __name__ == '__main__':
    main()
