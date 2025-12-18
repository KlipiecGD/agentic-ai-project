import datetime
import os
import sys
from google.adk.agents import LlmAgent
from google.adk.tools.google_search_tool import google_search

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
)

from src.instructions.instructions_loader import instructions_loader
from src.config.config import config
from src.logging_utils.logger import logger


def create_news_agent() -> LlmAgent:
    """
    Create and configure a news search agent.
    The agent uses LLM capabilities to analyze and summarize news articles.
    Returns:
        LlmAgent: Configured news search agent
    """
    model = config.news_search_agent.get("model_name", "gemini-2.5-flash")

    current_date = datetime.datetime.now().strftime("%Y-%m-%d")

    instruction = instructions_loader.get_news_search_agent_instructions(
        current_date=current_date
    )

    news_agent = LlmAgent(
        name="news_search_agent",
        model=model,
        description="Agent that searches for the latest news on a specific topic",
        instruction=instruction,
        tools=[google_search],
    )

    logger.info("News search agent created successfully.")
    return news_agent


root_agent = create_news_agent()
