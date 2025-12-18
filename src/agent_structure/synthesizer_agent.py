import datetime
from google.adk.agents import LlmAgent

from src.instructions.instructions_loader import instructions_loader
from src.config.config import config
from src.logging_utils.logger import logger


def create_synthesizer_agent() -> LlmAgent:
    """
    Create and configure the synthesizer agent that generates responses based on user queries.
    Returns:
        LlmAgent: Configured synthesizer agent
    """
    model = config.synthesizer_agent.get("model_name", "gemini-2.5-flash")

    current_date = datetime.datetime.now().strftime("%Y-%m-%d")

    instruction = instructions_loader.get_synthesizer_agent_instructions(
        current_date=current_date
    )

    synthesizer_agent = LlmAgent(
        name="synthesizer_agent",
        model=model,
        description="Agent that generates responses based on gathered information from user queries",
        instruction=instruction,
    )

    logger.info("Synthesizer sub-agent created successfully.")
    return synthesizer_agent
