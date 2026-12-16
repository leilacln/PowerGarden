"""Streamlit Community Cloud entrypoint. Start: streamlit run app.py."""
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from cloud_api import handle_packet

st.set_page_config(page_title='Power Garden', page_icon='🌱', layout='wide',
                   initial_sidebar_state='collapsed')
st.markdown('''<style>
[data-testid="stMainBlockContainer"] {max-width:1500px;padding:0.6rem 0.6rem 0;}
[data-testid="stAppViewContainer"] {background:#e7ead3;}
</style>''', unsafe_allow_html=True)

# A stable key preserves the existing iframe and its animation/game state.
game = components.declare_component('power_garden',
    path=str(Path(__file__).resolve().parent / 'cloud_frontend'))
request = game(response=st.session_state.get('garden_cloud_response'),
               key='power_garden_game', default=None)

if isinstance(request, dict) and request.get('id') != st.session_state.get('garden_cloud_processed'):
    try:
        response = handle_packet(request)
    except (ValueError, TypeError, OverflowError) as exc:
        response = {'id': request.get('id'), 'error': str(exc), 'results': []}
    st.session_state.garden_cloud_response = response
    st.session_state.garden_cloud_processed = request.get('id')
    st.rerun()
