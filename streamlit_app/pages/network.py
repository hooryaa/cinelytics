from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components

from streamlit_app.data import DatabaseQueryError, DatabaseUnavailableError, get_network_data, get_operator_options
from streamlit_app.style import inject_style
from streamlit_app.utils import import_optional, render_empty_state

Network = import_optional('pyvis.network').Network if import_optional('pyvis.network') is not None else None


def show_network() -> None:
    inject_style()
    st.title('Collaboration Network')
    st.markdown('Explore relationships between movies, directors, actors, and studios with an interactive network graph.')

    try:
        options = get_operator_options()
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return

    if not options['studios']:
        render_empty_state('No network data is available yet. Run the ingestion pipeline first.')
        return

    limit = st.slider('Max movies in network', 10, 80, value=40, step=10)
    try:
        nodes, edges = get_network_data(limit=limit)
    except (DatabaseUnavailableError, DatabaseQueryError) as exc:
        render_empty_state(str(exc))
        return

    if Network is None:
        st.warning('The `pyvis` package is not installed, so the collaboration network is unavailable. Install `pyvis` to enable this visualization.')
        return

    if not nodes or not edges:
        render_empty_state('Insufficient data to build the collaboration network.')
        return

    net = Network(height='700px', width='100%', bgcolor='#ffffff', font_color='#333333')
    net.toggle_physics(True)
    for node in nodes:
        group = node['group']
        color = '#0f4c81' if group == 'movie' else '#1f77b4' if group == 'director' else '#ff7f0e' if group == 'actor' else '#2ca02c'
        net.add_node(node['id'], label=node['label'], title=node['label'], color=color, shape='dot')
    for edge in edges:
        net.add_edge(edge['source'], edge['target'])

    net.show_buttons(filter_=['physics'])
    html = net.generate_html(notebook=True)
    components.html(html, height=740, scrolling=True)
