from pydantic import BaseModel, Field
from typing import Literal

from src.logging_utils.logger import logger


class GapItem(BaseModel):
    """
    Represents a single identified gap with severity level.

    Attributes:
        gap (str): Description of the information gap
        severity (str): Severity level - "critical", "medium", or "low"
    """

    gap: str = Field(description="Description of the identified gap")
    severity: Literal["critical", "medium", "low"] = Field(
        description="Severity level of the gap: critical, medium, or low"
    )


class CritiqueResponse(BaseModel):
    """
    Structured response from the critique agent.

    Attributes:
        completeness_score (float): Score for completeness (0-10)
        relevance_score (float): Score for relevance (0-10)
        clarity_score (float): Score for clarity (0-10)
        depth_score (float): Score for depth (0-10)
        identified_gaps (list[GapItem]): List of gaps with severity levels
        follow_up_queries (list[str]): Actionable questions to address the gaps
        reasoning (str): Detailed explanation of the evaluation
    """

    completeness_score: float = Field(
        ge=0.0,
        le=10.0,
        description="Score for how completely the response addresses all aspects (0-10)",
    )
    relevance_score: float = Field(
        ge=0.0,
        le=10.0,
        description="Score for how relevant the response is to the query (0-10)",
    )
    clarity_score: float = Field(
        ge=0.0,
        le=10.0,
        description="Score for how clear and well-structured the response is (0-10)",
    )
    depth_score: float = Field(
        ge=0.0,
        le=10.0,
        description="Score for the depth and detail level of the response (0-10)",
    )
    identified_gaps: list[GapItem] = Field(
        default_factory=list,
        description="List of specific information gaps with severity levels",
    )
    follow_up_queries: list[str] = Field(
        default_factory=list,
        description="Specific questions that would improve the response",
    )
    reasoning: str = Field(
        description="Detailed explanation of the critique evaluation"
    )

    def model_post_init(self, __context) -> None:
        """Log critique summary after initialization"""
        critical_gaps = sum(
            1 for gap in self.identified_gaps if gap.severity == "critical"
        )
        medium_gaps = sum(1 for gap in self.identified_gaps if gap.severity == "medium")
        low_gaps = sum(1 for gap in self.identified_gaps if gap.severity == "low")

        logger.info(
            f"Critique created: Completeness={self.completeness_score:.1f}, "
            f"Relevance={self.relevance_score:.1f}, "
            f"Clarity={self.clarity_score:.1f}, "
            f"Depth={self.depth_score:.1f}, "
            f"Gaps: {critical_gaps} critical, {medium_gaps} medium, {low_gaps} low"
        )
