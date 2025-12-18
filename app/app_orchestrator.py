import os
import sys
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.agent_structure.main_agent import create_orchestrator_agent
from app.shared_ui import (
    configure_page,
    initialize_session_state,
    render_header,
    render_sidebar,
    setup_session,
    display_chat_history,
    handle_user_input,
)


def main():
    """Main application entry point."""
    # Configure page
    configure_page()

    # Initialize session state
    initialize_session_state()

    # Render UI components
    render_header()
    render_sidebar()

    # Setup session and agent
    status_placeholder = st.empty()
    if not setup_session(create_orchestrator_agent):
        return

    # Display chat history
    display_chat_history()

    # Process pending query from example button
    if st.session_state.pending_query:
        prompt = st.session_state.pending_query
        st.session_state.pending_query = None
        handle_user_input(prompt, status_placeholder)
        st.rerun()

    # Handle chat input
    if prompt := st.chat_input("Ask a question about the IFC Annual Report 2024..."):
        handle_user_input(prompt, status_placeholder)


if __name__ == "__main__":
    main()