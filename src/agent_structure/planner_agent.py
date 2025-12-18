import datetime
from google.adk.agents import LlmAgent

from src.instructions.instructions_loader import instructions_loader
from src.config.config import config
from src.logging_utils.logger import logger


def create_planner_agent() -> LlmAgent:
    """
    Create and configure the planner agent that organizes tasks and manages workflows.
    Returns:
        LlmAgent: Configured planner agent
    """
    model = config.planner_agent.get("model_name", "gemini-2.5-flash")

    current_date = datetime.datetime.now().strftime("%Y-%m-%d")

    instruction = instructions_loader.get_planner_agent_instructions(
        max_iterations=config.planner_agent.get("max_iterations", 2),
        current_date=current_date,
    )

    planner_agent = LlmAgent(
        name="planner_agent",
        model=model,
        description="Agent that plans and organizes tasks for execution based on input requests",
        instruction=instruction,
    )

    logger.info("Planner agent created successfully.")
    return planner_agent
