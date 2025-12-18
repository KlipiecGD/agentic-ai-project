import yaml
from pathlib import Path
from typing import Any, Optional


class InstructionsLoader:
    """Loads and manages instructions from YAML configuration file."""

    def __init__(self, yaml_path: Optional[str] = None) -> None:
        """
        Initialize the instructions loader.

        Args:
            yaml_path (str): Optional custom path. If None, uses default relative to this file.
        """
        if yaml_path:
            self.yaml_path = Path(yaml_path)
        else:
            # Dynamically get the path relative to this python file
            self.yaml_path = Path(__file__).parent / "instructions.yaml"

        self._instructions = self._load_yaml()

    def _load_yaml(self) -> dict[str, Any]:
        """
        Load the YAML file and return its contents.
        Returns:
            dict: Parsed YAML content
        """
        try:
            with open(self.yaml_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Instructions file not found: {self.yaml_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML file: {e}")

    @property
    def instructions(self) -> dict[str, Any]:
        """
        Get the loaded instructions.

        Returns:
            dict: Instructions data
        """
        return self._instructions

    def get_websearch_agent_instructions(self, current_date: str) -> str:
        """
        Get instructions for the web search agent.

        Args:
            current_date (str): Current date for context

        Returns:
            str: Web search agent instructions
        """
        instructions = self._instructions.get(
            "websearch_agent_instructions", ""
        ).format(current_date=current_date)
        return instructions

    def get_financial_data_agent_instructions(
        self, websites: list[str], current_date: str
    ) -> str:
        """
        Get instructions for the financial data agent.

        Args:
            websites (list[str]): List of websites to include in the instructions
            current_date (str): Current date for context

        Returns:
            str: Financial data agent instructions
        """
        instructions = self._instructions.get(
            "financial_data_agent_instructions", ""
        ).format(
            websites="\n".join(f"- {site}" for site in websites),
            current_date=current_date,
        )
        return instructions

    def get_news_search_agent_instructions(self, current_date: str) -> str:
        """
        Get instructions for the news search agent.

        Args:
            current_date (str): Current date for context

        Returns:
            str: News search agent instructions
        """
        instructions = self._instructions.get(
            "news_search_agent_instructions", ""
        ).format(current_date=current_date)
        return instructions

    def get_critique_agent_instructions(
        self, quality_threshold: float, current_date: str
    ) -> str:
        """
        Get instructions for the response critique agent.

        Args:
            quality_threshold (float): Quality score threshold for refinement
            current_date (str): Current date for accuracy assessment

        Returns:
            str: Critique agent instructions
        """
        instructions = self._instructions.get("critique_agent_instructions", "").format(
            quality_threshold=quality_threshold, current_date=current_date
        )
        return instructions

    def get_main_agent_instructions(
        self, max_iterations: int, current_date: str
    ) -> str:
        """
        Get instructions for the main agent with mulitple tools

        Args:
            max_iterations (int): Maximum number of refinement iterations
            current_date (str): Current date for accuracy assessment

        Returns:
            str: Agent with critique and canvas instructions
        """
        instructions = self._instructions.get("main_agent_instructions", "").format(
            max_iterations=max_iterations, current_date=current_date
        )
        return instructions

    def get_planner_agent_instructions(
        self, max_iterations: int, current_date: str
    ) -> str:
        """
        Get instructions for the planner agent.
        Args:
            max_iterations (int): Maximum number of refinement iterations
            current_date (str): Current date for context

        Returns:
            str: Planner agent instructions
        """
        instructions = self._instructions.get("planner_agent_instructions", "").format(
            max_iterations=max_iterations, current_date=current_date
        )
        return instructions

    def get_synthesizer_agent_instructions(self, current_date: str) -> str:
        """
        Get instructions for the synthesizer agent.
        Args:
            current_date (str): Current date for context

        Returns:
            str: Synthesizer agent instructions
        """
        instructions = self._instructions.get(
            "synthesizer_agent_instructions", ""
        ).format(current_date=current_date)
        return instructions

    def get_orchestrator_agent_instructions(self) -> str:
        """
        Get instructions for the orchestrator agent.
        Returns:
            str: Orchestrator agent instructions
        """
        instructions = self._instructions.get(
            "orchestrator_agent_instructions", ""
        )
        return instructions


# Global instance for easy access
instructions_loader = InstructionsLoader()
