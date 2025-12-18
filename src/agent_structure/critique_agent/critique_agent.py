import datetime

from google.adk.agents import LlmAgent

from src.structured_output.critique_response import CritiqueResponse
from src.instructions.instructions_loader import instructions_loader
from src.config.config import config
from src.logging_utils.logger import logger


def create_critique_agent() -> LlmAgent:
    """
    Create and configure the critique agent that evaluates responses.
    Returns:
        LlmAgent: Configured critique agent
    """
    model = config.critique_agent.get("model_name", "gemini-2.5-flash")

    current_date = datetime.datetime.now().strftime("%Y-%m-%d")

    instruction = instructions_loader.get_critique_agent_instructions(
        quality_threshold=config.critique_agent.get("quality_threshold", 0.8),
        current_date=current_date,
    )

    critique_agent = LlmAgent(
        name="critique_agent",
        model=model,
        description="Evaluates responses and provides structured critiques",
        instruction=instruction,
        output_schema=CritiqueResponse,
    )

    logger.info("Critique agent created successfully.")
    return critique_agent
