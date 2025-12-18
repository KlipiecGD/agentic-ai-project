import os
import sys
import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from src.config.config import config
from src.instructions.instructions_loader import instructions_loader

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"


def create_financial_data_agent() -> LlmAgent:
    """
    Create and configure an LLM agent specialized in financial data analysis.
    The agent uses an MCP Toolset to fetch and analyze financial data from specified websites.
    Returns:
        LlmAgent: Configured financial data analysis agent
    """

    # Get the model name from the configuration
    model_name = config.financial_data_agent.get("model_name", "gemini-2.5-flash")

    # Get the list of websites from the configuration
    websites = config.financial_data_agent.get("websites", [])

    current_date = datetime.datetime.now().strftime("%Y-%m-%d")

    instruction = instructions_loader.get_financial_data_agent_instructions(
        websites, current_date=current_date
    )

    # Create the financial data analysis agent
    financial_agent = LlmAgent(
        model=model_name,
        name="financial_data_agent",
        instruction=instruction,
        tools=[
            MCPToolset(
                connection_params=StdioConnectionParams(
                    server_params=StdioServerParameters(
                        command="docker", args=["run", "-i", "--rm", "mcp/fetch"]
                    ),
                ),
            )
        ],
    )

    return financial_agent
