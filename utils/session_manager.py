"""
utils/session_manager.py
Initialisation centralisée du session_state Streamlit.
"""

import streamlit as st


def init_session_state():
    """Initialise toutes les clés du session_state si elles n'existent pas."""
    defaults = {
        "chat_history"   : [],
        "pdf_processed"  : False,
        "current_file"   : None,
        "raw_text"       : "",
        "top_k"          : 6,
        "quiz_data"      : None,
        "quiz_answers"   : {},
        "quiz_submitted" : False,
        "flashcard_data" : None,
        "fc_index"       : 0,
        "fc_flipped"     : False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
