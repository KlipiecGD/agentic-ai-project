import yaml
from pathlib import Path
from typing import Any, Optional


class Config:
    """Configuration class that loads and provides access to config values."""

    def __init__(self, config_path: Optional[str] = None) -> None:
        """
        Initialize configuration from YAML file.

        Args:
            config_path (str): Path to the config YAML file
        """
        # Determine the location of this file (src/config/config.py)
        current_file = Path(__file__)
        
        # Calculate Project Root: src/config/ -> src/ -> Project Root
        self.project_root = current_file.parent.parent.parent

        if config_path:
            config_file = Path(config_path)
        else:
            # Dynamically get the path relative to this python file
            config_file = current_file.parent / "config.yaml"

        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_file, "r") as f:
            self._config = yaml.safe_load(f)
            
        # Automatically resolve relative paths against the project root
        self._resolve_paths()

    def _resolve_paths(self) -> None:
        """
        Converts relative paths in the config to absolute paths 
        based on the project root.
        """
        loader_config = self._config.get("loader", {})
        
        # List of keys that contain paths needing resolution
        path_keys = ["document_path", "index_path"]
        
        for key in path_keys:
            if key in loader_config:
                path_val = loader_config[key]
                # If path is relative, make it absolute using project_root
                if not Path(path_val).is_absolute():
                    loader_config[key] = str(self.project_root / path_val)

    def get(self, key_path: str, default: Optional[Any] = None) -> Optional[Any]:
        """
        Get a configuration value using dot notation.

        Args:
            key_path (str): Dot-separated path to config value (e.g., 'gcp.project_id')
            default: Default value if key not found

        Returns:
                Configuration value or default

        Example:
            >>> config.get('rag.model.name')
            "gemini-2.5-flash"
        """
        keys = key_path.split(".")
        value = self._config

        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default

    @property
    def rag(self) -> dict[str, Any]:
        """
        RAG configuration.
        Returns:
            dict: RAG configuration dictionary.
        """
        return self._config.get("rag", {})

    @property
    def main_agent(self) -> dict[str, Any]:
        """
        Main agent configuration.
        Returns:
            dict: Main agent configuration dictionary.
        """
        return self._config.get("main_agent", {})

    @property
    def loader(self) -> dict[str, Any]:
        """
        Loader configuration.
        Returns:
            dict: Loader configuration dictionary.
        """
        return self._config.get("loader", {})

    @property
    def image_description(self) -> dict[str, Any]:
        """
        Image description configuration.
        Returns:
            dict: Image description configuration dictionary.
        """
        return self._config.get("multimodal", {}).get("images", {})

    @property
    def table_description(self) -> dict[str, Any]:
        """
        Table description configuration.
        Returns:
            dict: Table description configuration dictionary.
        """
        return self._config.get("multimodal", {}).get("tables", {})

    @property
    def vector_store(self) -> dict[str, Any]:
        """
        Vector store configuration.
        Returns:
            dict: Vector store configuration dictionary.
        """
        return self._config.get("vector_store", {})

    @property
    def adk_session(self) -> dict[str, Any]:
        """
        ADK session configuration.
        Returns:
            dict: ADK session configuration dictionary.
        """
        return self._config.get("adk_session", {})

    @property
    def streaming(self) -> dict[str, Any]:
        """
        Streaming configuration.
        Returns:
            dict: Streaming configuration dictionary.
        """
        return self._config.get("streaming", {})

    @property
    def streaming_char(self) -> dict[str, Any]:
        """
        Streaming character configuration.
        Returns:
            dict: Streaming character configuration dictionary.
        """
        return self.streaming.get("char", {})

    @property
    def streaming_word(self) -> dict[str, Any]:
        """
        Streaming word configuration.
        Returns:
            dict: Streaming word configuration dictionary.
        """
        return self.streaming.get("word", {})

    @property
    def streaming_chunk(self) -> dict[str, Any]:
        """
        Streaming chunk configuration.
        Returns:
            dict: Streaming chunk configuration dictionary.
        """
        return self.streaming.get("chunk", {})

    @property
    def streaming_adaptive(self) -> dict[str, Any]:
        """
        Streaming adaptive configuration.
        Returns:
            dict: Streaming adaptive configuration dictionary.
        """
        return self.streaming.get("adaptive", {})

    @property
    def web_search_agent(self) -> dict[str, Any]:
        """
        Web search agent configuration.
        Returns:
            dict: Web search agent configuration dictionary.
        """
        return self._config.get("web_search_agent", {})

    @property
    def financial_data_agent(self) -> dict[str, Any]:
        """
        Financial data agent configuration.
        Returns:
            dict: Financial data agent configuration dictionary.
        """
        return self._config.get("financial_data_agent", {})

    @property
    def critique_agent(self) -> dict[str, Any]:
        """
        Critique agent configuration.
        Returns:
            dict: Critique agent configuration dictionary.
        """
        return self._config.get("critique_agent", {})

    @property
    def news_search_agent(self) -> dict[str, Any]:
        """
        News search agent configuration.
        Returns:
            dict: News search agent configuration dictionary.
        """
        return self._config.get("news_agent", {})

    @property
    def canvas_agent(self) -> dict[str, Any]:
        """
        Canvas agent configuration.
        Returns:
            dict: Canvas agent configuration dictionary.
        """
        return self._config.get("canvas_agent", {})

    @property
    def planner_agent(self) -> dict[str, Any]:
        """
        Planner agent configuration.
        Returns:
            dict: Planner agent configuration dictionary.
        """
        return self._config.get("planner_agent", {})

    @property
    def synthesizer_agent(self) -> dict[str, Any]:
        """
        Synthesizer agent configuration.
        Returns:
            dict: Synthesizer agent configuration dictionary.
        """
        return self._config.get("synthesizer_agent", {})

    @property
    def orchestrator_agent(self) -> dict[str, Any]:
        """
        Orchestrator agent configuration.
        Returns:
            dict: Orchestrator agent configuration dictionary.
        """
        return self._config.get("orchestrator_agent", {})


# Create a global config instance
config = Config()