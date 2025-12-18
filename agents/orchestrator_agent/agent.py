import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from google.adk.agents.llm_agent import Agent
from src.agent_structure.main_agent import create_orchestrator_agent
from src.config.config import config
from src.logging_utils.logger import logger
from src.agent_structure.document_search_tool import document_search_tool


def initialize_agent() -> Agent:
    """
    Initialize the agent and load document index.
    Returns:
        Agent: Initialized agent
    """
    try:
        document_path = config.loader.get(
            "document_path", "documents/ifc-annual-report-2024-financials.pdf"
        )
        logger.info(f"Building/loading document index from: {document_path}")

        document_search_tool.build_or_load_index(file_path=document_path)
        agent = create_orchestrator_agent()

        logger.info("Agent initialized successfully")
        return agent
    except Exception as e:
        logger.error(f"Error initializing agent: {e}")
        raise


root_agent = initialize_agent()
