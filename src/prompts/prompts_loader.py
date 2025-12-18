import yaml
from pathlib import Path
from typing import Any, Optional


class PromptLoader:
    """Loads and manages prompts from YAML configuration file."""

    def __init__(self, yaml_path: Optional[str] = None) -> None:
        """
        Initialize the prompt loader.

        Args:
            yaml_path (str): Path to the prompts YAML file
        """
        if yaml_path:
            self.yaml_path = Path(yaml_path)
        else:
            # Dynamically get the path relative to this python file
            self.yaml_path = Path(__file__).parent / "prompts.yaml"

        self._prompts = self._load_yaml()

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
            raise FileNotFoundError(f"Prompts file not found: {self.yaml_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML file: {e}")

    def get_table_description_prompt(self, context: str, table_markdown: str) -> str:
        """
        Get the table description prompt

        Args:
            context (str): Surrounding context text
            table_markdown (str): Table in markdown format
        Returns:

        """
        return self._prompts["table_description_prompt"].format(
            context=context, table_markdown=table_markdown
        )

    def get_image_description_prompt(self, context: str) -> str:
        """
        Get the image description prompt

        Args:
            context (str): Surrounding context text
        Returns:

        """
        return self._prompts["image_description_prompt"].format(context=context)

    def get_multimodal_prompt(self, context: str, question: str) -> str:
        """
        Get the multimodal prompt for a given context and question.

        Args:
            context (str): The context to include in the prompt.
            question (str): The question to include in the prompt.

        Returns:
            str: Formatted multimodal prompt
        """
        return self._prompts["multimodal_prompt"].format(
            context=context, question=question
        )


# Global instance for easy access
prompt_loader = PromptLoader()
