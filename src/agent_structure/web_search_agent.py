import datetime

from google.adk.tools.google_search_tool import google_search
from google.adk.agents import LlmAgent

from src.config.config import config
from src.instructions.instructions_loader import instructions_loader


def create_web_search_agent() -> LlmAgent:
    """
    Create a web search agent that uses the Google Search tool.
    Returns:
        LlmAgent: Configured web search agent
    """
    model = config.web_search_agent.get("model_name", "gemini-2.5-flash")

    current_date = datetime.datetime.now().strftime("%Y-%m-%d")

    instruction = instructions_loader.get_websearch_agent_instructions(
        current_date=current_date
    )

    # Create the web search agent
    websearch_agent = LlmAgent(
        name="websearch_agent",
        model=model,
        description="Handles web searches using Google Search tool",
        instruction=instruction,
        tools=[google_search],
    )

    return websearch_agent
