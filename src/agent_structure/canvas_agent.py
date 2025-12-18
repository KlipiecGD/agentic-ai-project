from google.adk.agents import LlmAgent

from src.structured_output.canvas import CanvasRequest, CanvasResponse
from src.instructions.instructions_loader import instructions_loader
from src.config.config import config
from src.logging_utils.logger import logger


def create_canvas_preparation_agent() -> LlmAgent:
    """
    Create an agent specialized in preparing input data for canvas processing.
    Returns:
        LlmAgent: Configured canvas preparation agent
    """
    model = config.canvas_agent.get("model_name", "gemini-2.5-flash")

    canvas_prep_agent = LlmAgent(
        name="canvas_preparation_agent",
        model=model,
        description="Agent that specializes in preparing input data for canvas processing",
        instruction=instructions_loader.instructions["canvas_preparation_instructions"],
        output_schema=CanvasRequest,
    )

    logger.info("Canvas preparation agent created successfully.")
    return canvas_prep_agent


def create_canvas_agent() -> LlmAgent:
    """
    Create an agent specialized in handling canvas-related tasks.
    Returns:
        LlmAgent: Configured canvas agent
    """
    model = config.canvas_agent.get("model_name", "gemini-2.5-flash")

    canvas_agent = LlmAgent(
        name="canvas_agent",
        model=model,
        description="Agent that specializes in handling canvas-related tasks",
        instruction=instructions_loader.instructions["canvas_agent_instructions"],
        output_schema=CanvasResponse,
    )

    logger.info("Canvas agent created successfully.")
    return canvas_agent
