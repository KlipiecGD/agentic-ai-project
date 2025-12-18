from pydantic import BaseModel, Field
from typing import Optional

from src.logging_utils.logger import logger


class CanvasRequest(BaseModel):
    """Input schema for canvas generation.
    Attributes:
        document_type (str): Type of document to generate
        format (str): Desired output format
        content_data (dict): Data to include in the document
        references (bool): Whether to include references
        programming_language (str, optional): Language for code generation
        sections (list[str], optional): Required sections in order
        length_target (str, optional): Desired length of the document
    """

    document_type: str = Field(
        description="Type: 'report', 'summary', 'analysis', 'code'"
    )
    format: str = Field(
        default="markdown", description="Output format: 'markdown', 'html', 'code'"
    )
    content_data: dict = Field(
        description="Gathered data to include in generated canvas"
    )
    references: bool = Field(
        default=True, description="Whether to include references to data sources"
    )
    programming_language: Optional[str] = Field(
        default=None, description="Programming language for code generation"
    )
    sections: Optional[list[str]] = Field(
        default_factory=list, description="Required sections in order"
    )
    length_target: Optional[str] = Field(
        default="medium", description="The desired length: 'short', 'medium', 'long'"
    )

    def model_post_init(self, __context) -> None:
        """Log canvas request summary after initialization"""
        try:
            logger.info(
                f"CanvasRequest created: Type={self.document_type}, Format={self.format}"
            )
        except Exception as e:
            logger.error(f"Error in CanvasRequest post init: {e}")


class CanvasResponse(BaseModel):
    """
    Structured response schema for canvas model.
    Attributes:
        canvas_content (str): The generated canvas content in the specified format
        format (str): The format of the generated canvas (e.g., 'markdown', 'html', 'code')
        title (str, optional): Title of the generated canvas
        summary (str, optional): Brief summary of the generated canvas
        references (list[str], optional): List of references used in the canvas
    """

    canvas_content: str = Field(
        description="The generated canvas content in the specified format"
    )
    format: str = Field(
        description="The format of the generated canvas (e.g., 'markdown', 'html', 'code')"
    )
    title: Optional[str] = Field(
        default=None, description="Title of the generated canvas"
    )
    summary: Optional[str] = Field(
        default=None, description="Brief summary of the generated canvas"
    )
    references: Optional[list[str]] = Field(
        default_factory=list, description="List of references used in the canvas"
    )

    def model_post_init(self, __context) -> None:
        """Log canvas response summary after initialization"""
        try:
            logger.info(
                f"CanvasResponse created: Format={self.format}, "
                f"Title={'Provided' if self.title else 'Not Provided'}, "
            )
        except Exception as e:
            logger.error(f"Error in CanvasResponse post init: {e}")
