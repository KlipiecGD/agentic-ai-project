import datetime

from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.agents.remote_a2a_agent import (
    RemoteA2aAgent,
    AGENT_CARD_WELL_KNOWN_PATH,
)
from src.agent_structure.planner_agent import create_planner_agent
from src.agent_structure.synthesizer_agent import create_synthesizer_agent
from src.agent_structure.document_search_tool import search_documents
from src.agent_structure.web_search_agent import create_web_search_agent
from src.config.config import config
from src.logging_utils.logger import logger
from src.instructions.instructions_loader import instructions_loader
from src.agent_structure.financial_data_agent import create_financial_data_agent
from src.agent_structure.critique_agent.critique_agent import create_critique_agent
from src.agent_structure.critique_agent.critique_utils import (
    decide_refinement,
    calculate_quality_score,
)
from src.agent_structure.canvas_agent import (
    create_canvas_preparation_agent,
    create_canvas_agent,
)


def create_main_agent() -> Agent:
    """
    Create an agent that can use document search, Google search, financial data analysis tools, and an A2A news sub-agent.
    It also includes a critique sub-agent for refining responses. Additionally, it has canvas processing capabilities.
    Returns:
        Agent: Configured agent with access to document search, Google search, financial data tools, A2A news sub-agent, critique sub-agent, and canvas processing capabilities
    """
    model = config.main_agent.get("model_name", "gemini-2.5-flash")

    # Create the web search sub-agent
    web_search_sub_agent = create_web_search_agent()

    # Create the financial data analysis sub-agent
    financial_data_sub_agent = create_financial_data_agent()

    # Create the critique sub-agent
    critique_sub_agent = create_critique_agent()

    # Create the A2A news sub-agent
    a2a_news_agent = RemoteA2aAgent(
        name="a2a_news_agent",
        description="Agent that searches for the latest news on a specific topic",
        agent_card=config.news_search_agent.get(
            "model_card_path",
            f"http://localhost:8001/a2a/news_search_agent/{AGENT_CARD_WELL_KNOWN_PATH}",
        ),
    )

    # Create the canvas preparation and canvas agents
    canvas_preparation_agent = create_canvas_preparation_agent()
    canvas_agent = create_canvas_agent()

    current_date = datetime.datetime.now().strftime("%Y-%m-%d")

    # Load instructions for agent with critique capabilities
    instructions = instructions_loader.get_main_agent_instructions(
        max_iterations=config.critique_agent.get("max_iterations", 3),
        current_date=current_date,
    )
    # Create the main agent with critique capabilities
    agent = Agent(
        name="main_agent",
        model=model,
        description="Agent that utilizes document search, Google search, financial data tools and an A2A news sub-agent. "
        "It also includes a critique and refinement loop. Additionally, it has canvas processing capabilities.",
        instruction=instructions,
        tools=[
            search_documents,
            AgentTool(web_search_sub_agent),
            AgentTool(financial_data_sub_agent),
            AgentTool(a2a_news_agent),
            AgentTool(critique_sub_agent),
            AgentTool(canvas_preparation_agent),
            AgentTool(canvas_agent),
            calculate_quality_score,
            decide_refinement,
        ],
    )

    logger.info("Agent with canvas capabilities created successfully.")
    return agent


def create_orchestrator_agent() -> Agent:
    """
    Create the orchestrator agent that follows the planner plan and utilizes various sub-agents and tools.
    Returns:
        Agent: Configured orchestrator agent
    """
    model = config.orchestrator_agent.get("model_name", "gemini-2.5-pro")

    # Create the planner sub-agent
    planner_sub_agent = create_planner_agent()

    # Create the synthesizer sub-agent
    synthesizer_sub_agent = create_synthesizer_agent()

    # Create the web search sub-agent
    web_search_sub_agent = create_web_search_agent()

    # Create the financial data analysis sub-agent
    financial_data_sub_agent = create_financial_data_agent()

    # Create the critique sub-agent
    critique_sub_agent = create_critique_agent()

    # Create the A2A news sub-agent
    a2a_news_agent = RemoteA2aAgent(
        name="a2a_news_agent",
        description="Agent that searches for the latest news on a specific topic",
        agent_card=config.news_search_agent.get(
            "model_card_path",
            f"http://localhost:8001/a2a/news_search_agent/{AGENT_CARD_WELL_KNOWN_PATH}",
        ),
    )
    # Create the canvas preparation and canvas agents
    canvas_preparation_agent = create_canvas_preparation_agent()
    canvas_agent = create_canvas_agent()

    # Load instructions for the orchestrator agent
    instructions = instructions_loader.get_orchestrator_agent_instructions()

    # Create the orchestrator agent
    agent = Agent(
        name="orchestrator_agent",
        model=model,
        description="Orchestrator agent that follows the planner plan and utilizes various sub-agents and tools.",
        instruction=instructions,
        tools=[
            AgentTool(planner_sub_agent),
            AgentTool(synthesizer_sub_agent),
            search_documents,
            AgentTool(web_search_sub_agent),
            AgentTool(financial_data_sub_agent),
            AgentTool(a2a_news_agent),
            AgentTool(canvas_preparation_agent),
            AgentTool(canvas_agent),
            AgentTool(critique_sub_agent),
            calculate_quality_score,
            decide_refinement,
        ]
    )

    logger.info("Orchestrator agent created successfully.")
    return agent
