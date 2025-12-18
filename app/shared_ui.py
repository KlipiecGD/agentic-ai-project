import os
import sys
import asyncio
import streamlit as st
from typing import Callable

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from google.genai.types import FinishReason
from google.adk.runners import Runner
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from google.genai import types

from src.agent_structure.document_search_tool import document_search_tool
from src.config.config import config
from src.ui.streaming import stream_to_streamlit
from src.logging_utils.logger import logger


# Constants
APP_NAME = config.adk_session.get("app_name", "IFC Annual Report Assistant")
USER_ID = config.adk_session.get("user_id", "user_123")

EXAMPLE_QUESTIONS = [
    "What is IFC's main mission?",
    "What is Google Agent Development Kit (ADK)?",
    "What are the most active stocks today?",
    "Search for recent news about AI advancements.",
    "Generate a canvas of medium length summarizing IFC's mission and goals.",
]


def configure_page() -> None:
    """Configure Streamlit page settings."""
    st.set_page_config(
        page_title="AI Agent Assistant",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded",
    )


async def initialize_session(session_id: str) -> tuple:
    """
    Create session asynchronously.
    
    Args:
        session_id (str): Unique session identifier
        
    Returns:
        tuple: session_service and session objects
    """
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=session_id
    )
    return session_service, session


@st.cache_resource
def initialize_agent(_agent_factory: Callable[[], Agent]) -> Agent:
    """
    Initialize the agent and load document index.
    
    Args:
        agent_factory: Function that creates and returns the agent (with _ prefix for caching)
        
    Returns:
        Agent: Initialized agent
    """
    try:
        document_path = config.loader.get(
            "document_path", "documents/ifc-annual-report-2024-financials.pdf"
        )
        logger.info(f"Building/loading document index from: {document_path}")

        document_search_tool.build_or_load_index(file_path=document_path)
        agent = _agent_factory()

        logger.info("Agent initialized successfully")
        return agent
    except Exception as e:
        logger.error(f"Error initializing agent: {e}")
        raise


def run_query(query: str, runner: Runner, session_id: str) -> str:
    """
    Run a query through the agent and return the response.

    Args:
        query (str): User question
        runner (Runner): The agent runner
        session_id (str): Current session ID

    Returns:
        str: Agent response
    """
    try:
        content = types.Content(role="user", parts=[types.Part(text=query)])
        events = runner.run(user_id=USER_ID, session_id=session_id, new_message=content)

        for event in events:
            if event.is_final_response():
                # Check if content exists before accessing parts
                if event.content and event.content.parts:
                    response_text = event.content.parts[0].text
                    if response_text is not None:
                        return response_text
                    else:
                        logger.warning("Response text is None")
                        return "The agent returned an empty response."

                # Handle cases like safety blocks or empty tool outputs
                logger.warning(
                    f"Received final response event with no content: {event}"
                )
                if hasattr(event, "finish_reason"):
                    if event.finish_reason == FinishReason.MALFORMED_FUNCTION_CALL:
                        logger.error("Malformed function call detected.")
                        return "Response generation stopped because of a malformed function call. Please try again."
                    logger.error(
                        f"Finish reason: {event.finish_reason}. Check logs for details."
                    )
                    return f"Response generation stopped due to: {event.finish_reason}. Please check logs for details."
                return "The agent completed the task but returned no text content."

        return "No response received from the agent."

    except Exception as e:
        error_msg = f"Error processing query: {str(e)}"
        logger.error(error_msg)
        raise


def initialize_session_state() -> None:
    """Initialize Streamlit session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "session_initialized" not in st.session_state:
        st.session_state.session_initialized = False

    if "pending_query" not in st.session_state:
        st.session_state.pending_query = None


def render_header() -> None:
    """Render the application header."""
    st.title("🤖 AI Agent Assistant")
    st.markdown(
        "Ask questions about the IFC Annual Report 2024 or any other topic using an intelligent AI agent "
        "that can search and analyze document content. You can also leverage Google Search for up-to-date information, financial data tool for "
        "information about stocks or news search subagent for the latest news. Additionally, the agent can generate structured canvas outputs to summarize information effectively. "
        "It can critique and refine its responses to ensure high quality."
    )


def render_sidebar() -> None:
    """Render the sidebar with example questions and action buttons."""
    with st.sidebar:
        # Example questions
        st.subheader("💡 Example Questions")
        for question in EXAMPLE_QUESTIONS:
            if st.button(question, key=f"example_{question}", width='stretch'):
                st.session_state.pending_query = question
                st.rerun()

        st.markdown("---")

        # Clear chat button
        if st.button("🗑️ Clear Chat History", width='stretch'):
            st.session_state.messages = []
            st.rerun()

        # Reset session button
        if st.button("🔄 Reset Session", width='stretch'):
            st.session_state.session_initialized = False
            st.session_state.messages = []
            st.rerun()


def setup_session(agent_factory: Callable[[], Agent]):
    """
    Initialize session and agent if not already done.
    
    Args:
        agent_factory: Function that creates and returns the agent
    """
    status_placeholder = st.empty()
    
    if not st.session_state.session_initialized:
        with st.spinner("🚀 Initializing AI agent and loading documents..."):
            try:
                # Generate unique session ID
                session_id = f"session_{st.session_state.get('session_count', 0)}"

                # Initialize session
                session_service, session = asyncio.run(initialize_session(session_id))

                # Initialize agent
                agent = initialize_agent(agent_factory)

                # Create runner
                runner = Runner(
                    agent=agent, app_name=APP_NAME, session_service=session_service
                )

                # Store in session state
                st.session_state.runner = runner
                st.session_state.session_id = session_id
                st.session_state.session_initialized = True
                st.session_state.session_count = (
                    st.session_state.get("session_count", 0) + 1
                )

                status_placeholder.success("✅ Agent initialized successfully!")
                logger.info(f"Session initialized: {session_id}")

            except Exception as e:
                status_placeholder.error(f"❌ Failed to initialize the agent: {str(e)}")
                logger.error(f"Initialization error: {e}")
                return False
    
    return True


def display_chat_history() -> None:
    """Display all messages in the chat history."""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def handle_user_input(prompt: str, status_placeholder) -> None:
    """
    Handle user input and generate response.
    
    Args:
        prompt: User's question
        status_placeholder: Streamlit placeholder for status messages
    """
    # Clear status
    status_placeholder.empty()

    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate assistant response
    with st.chat_message("assistant"):
        response_placeholder = st.empty()

        try:
            with st.spinner("🤔 Agent is thinking..."):
                response = run_query(
                    prompt, st.session_state.runner, st.session_state.session_id
                )

            # Stream the response
            stream_to_streamlit(response, response_placeholder)

            # Save message
            st.session_state.messages.append(
                {"role": "assistant", "content": response}
            )

        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            st.error(error_msg)
            logger.error(error_msg)