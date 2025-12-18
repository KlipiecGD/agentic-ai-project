import os
import time
import pickle
from typing import Any, Optional

from langchain_core.documents import Document
from langchain_google_vertexai import VertexAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from google.genai import types

from src.client.client_setup import get_client
from src.config.config import config
from src.config.safety_settings import SAFETY_SETTINGS
from src.logging_utils.logger import logger
from src.prompts.prompts_loader import prompt_loader

from src.preprocessing.tables_extractor import TableExtractor
from src.preprocessing.images_extractor import ImageExtractor
from src.preprocessing.metadata_modification import (
    extract_sections_and_enrich_docs,
    clean_metadata,
    get_section_info_by_page_from_docs,
)
from src.document_loader.document_loader import load_document
from src.preprocessing.semantic_text_splitter import semantic_documents_split

load_dotenv()


class DocumentSearchTool:
    """
    Multimodal document search tool for loading, splitting, creating vector store,
    searching documents with text, tables, and images, and generating answers.
    """

    def __init__(
        self,
        project_id: Optional[str] = None,
        location: Optional[str] = None,
        index_path: Optional[str] = None,
    ) -> None:
        """
        Initialize the DocumentSearchTool.

        Args:
            project_id: Google Cloud project ID. Defaults to GOOGLE_CLOUD_PROJECT env var.
            location: Google Cloud location. Defaults to GOOGLE_CLOUD_LOCATION env var.
            index_path: Path to save/load the FAISS index.
            
        Raises:
            ValueError: If required environment variables are not set.
        """
        # Get values from parameters or environment
        self.project_id = project_id or os.getenv("GOOGLE_CLOUD_PROJECT")
        self.location = location or os.getenv("GOOGLE_CLOUD_LOCATION")
        
        # Validate required parameters
        if not self.project_id:
            raise ValueError(
                "project_id must be provided or GOOGLE_CLOUD_PROJECT environment variable must be set"
            )
        if not self.location:
            raise ValueError(
                "location must be provided or GOOGLE_CLOUD_LOCATION environment variable must be set"
            )
        self.index_path = index_path
        self.client = get_client()
        self.embeddings = VertexAIEmbeddings(
            client=self.client,
            location=self.location,
            model=config.rag.get("embedding_model_name", "gemini-embedding-001"),
        )
        self.vector_store: Optional[FAISS] = None

        # Initialize extractors
        self.table_extractor = TableExtractor(llm_client=self.client)
        self.image_extractor = ImageExtractor(llm_client=self.client)

    def build_index(
        self,
        file_path: str,
        splitter_type: str = config.rag.get("splitter_type", "semantic"),
        batch_size: int = config.rag.get("batch_size", 250),
        save_description: bool = True,
    ) -> None:
        """
        Build a  FAISS index with text, tables, and images.

        Args:
            file_path (str): Path to the PDF document.
            splitter_type (str): Type of text splitter ("semantic" or "recursive").
            batch_size (int): Batch size for embedding generation.
            save_description (bool): Whether to save image and table descriptions.
        """
        logger.info("=" * 80)
        logger.info("Building FAISS Index with Text, Tables, and Images")
        logger.info("=" * 80)

        # Step 1: Extract tables
        logger.info("\n[1/7] Extracting tables from PDF...")
        tables = self.table_extractor.extract_tables_from_pdf(file_path)

        if save_description:
            with open("tables.pkl", "wb") as f:
                pickle.dump(tables, f)

        logger.info(f"Extracted {len(tables)} tables")

        # Step 2: Extract images
        logger.info("\n[2/7] Extracting images from PDF...")
        images = self.image_extractor.extract_images_from_pdf(file_path)

        if save_description:
            with open("images.pkl", "wb") as f:
                pickle.dump(images, f)

        logger.info(f"Extracted {len(images)} images")

        # Step 3: Load PDF documents
        logger.info("\n[3/7] Loading PDF documents...")
        documents = load_document(
            path=file_path, loader_type="pdfminer", extract_tables="markdown"
        )
        logger.info(f"Loaded {len(documents)} pages")

        # Step 4: Process metadata and sections
        logger.info("\n[4/7] Processing metadata and sections...")
        documents, _ = extract_sections_and_enrich_docs(documents)
        documents = clean_metadata(documents)
        logger.info(f"Processed {len(documents)} documents with sections")

        # Step 5: Split text into chunks
        logger.info("\n[5/7] Splitting text into chunks...")
        if splitter_type == "semantic":
            text_chunks = semantic_documents_split(documents)
        else:
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=config.rag.get("chunk_size", 1000),
                chunk_overlap=config.rag.get("chunk_overlap", 200),
            )
            text_chunks = text_splitter.split_documents(documents)
        logger.info(f"Created {len(text_chunks)} text chunks")

        # Step 6: Create table documents
        logger.info("\n[6/7] Creating table and image documents...")
        table_docs = []
        for table in tables:
            section_info = get_section_info_by_page_from_docs(
                page_num=table["page"], enriched_docs=documents
            )
            section = (
                section_info.get("section", "Unknown") if section_info else "Unknown"
            )
            section_number = (
                section_info.get("section_number", 0) if section_info else 0
            )

            # Store table with full data in metadata
            table_doc = Document(
                page_content=table["summary"],  # Use LLM summary for retrieval
                metadata={
                    "type": "table",
                    "table_id": table["id"],
                    "page": table["page"],
                    "section": section,
                    "section_number": section_number,
                    "num_rows": table["num_rows"],
                    "num_cols": table["num_cols"],
                    "table_markdown": table["table_markdown"],  # Full table stored here
                    "table_csv": table["table_csv"],
                    "context": table["context"],
                },
            )
            table_docs.append(table_doc)

        # Create image documents
        image_docs = []
        for image in images:
            section_info = get_section_info_by_page_from_docs(
                page_num=image["page"], enriched_docs=documents
            )
            section = (
                section_info.get("section", "Unknown") if section_info else "Unknown"
            )
            section_number = (
                section_info.get("section_number", 0) if section_info else 0
            )

            # Store image with base64 data in metadata
            image_doc = Document(
                page_content=image["description"],  # Use LLM description for retrieval
                metadata={
                    "type": "image",
                    "image_id": image["id"],
                    "page": image["page"],
                    "section": section,
                    "section_number": section_number,
                    "width": image["width"],
                    "height": image["height"],
                    "format": image["format"],
                    "image_base64": image["image_base64"],  # Full image stored here
                    "context": image["context"],
                },
            )
            image_docs.append(image_doc)

        logger.info(f"Created {len(table_docs)} table documents")
        logger.info(f"Created {len(image_docs)} image documents")

        # Step 7: Combine all documents and build FAISS index
        logger.info("\n[7/7] Building FAISS vector store...")
        all_documents = text_chunks + table_docs + image_docs
        logger.info(
            f"Total documents: {len(all_documents)} "
            f"({len(text_chunks)} text + {len(table_docs)} tables + {len(image_docs)} images)"
        )

        try:
            total_docs = len(all_documents)
            vector_store = None

            # Process in batches
            for i in range(0, total_docs, batch_size):
                batch = all_documents[i : i + batch_size]
                batch_num = (i // batch_size) + 1
                total_batches = (total_docs + batch_size - 1) // batch_size

                logger.info(
                    f"Processing batch {batch_num}/{total_batches} ({len(batch)} documents)..."
                )

                if vector_store is None:
                    vector_store = FAISS.from_documents(
                        documents=batch, embedding=self.embeddings
                    )
                else:
                    vector_store.add_documents(documents=batch)

                time.sleep(0.5)

            logger.info("Successfully created FAISS vector store with all documents.")
            self.vector_store = vector_store

            # Save the index to disk
            if self.index_path:
                self.save_index()

            logger.info("=" * 80)
            logger.info("FAISS Index Creation Complete")
            logger.info("=" * 80)
            logger.info(f"Text chunks: {len(text_chunks)}")
            logger.info(f"Tables: {len(table_docs)}")
            logger.info(f"Images: {len(image_docs)}")
            logger.info(f"Total documents: {len(all_documents)}")
            logger.info(f"Index saved to: {self.index_path}")
            logger.info("=" * 80)

        except Exception as e:
            logger.error(f"Error building index: {e}")
            self.vector_store = None

    def save_index(self) -> bool:
        """
        Save the FAISS index to disk.

        Returns:
            bool: True if successful, False otherwise.
        """
        if self.vector_store is None:
            logger.error("No vector store to save.")
            return False
        
        if self.index_path is None:
            logger.error("No index path specified. Cannot save index.")
            return False

        try:
            self.vector_store.save_local(self.index_path)
            logger.info(f"FAISS index saved to {self.index_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving FAISS index: {e}")
            return False

    def load_index(self) -> bool:
        """
        Load a previously saved FAISS index from disk.

        Returns:
            bool: True if successful, False otherwise.
        """
        if self.index_path is None:
            logger.error("No index path specified. Cannot load index.")
            return False
        
        try:
            # Check if index exists
            if not os.path.exists(self.index_path):
                logger.warning(f"No saved index found at {self.index_path}")
                return False

            self.vector_store = FAISS.load_local(
                self.index_path,
                self.embeddings,
                allow_dangerous_deserialization=True,  # Required for loading pickled data
            )
            logger.info(f"FAISS index loaded from {self.index_path}")
            logger.info(f"Index loaded with {self.vector_store.index.ntotal} vectors")
            return True
        except Exception as e:
            logger.error(f"Error loading FAISS index: {e}")
            return False

    def index_exists(self) -> bool:
        """
        Check if a saved index exists.

        Returns:
            bool: True if index exists, False otherwise.
        """
        if self.index_path is None:
            logger.error("No index path specified. Cannot check index existence.")
            return False
        return os.path.exists(os.path.join(self.index_path, "index.faiss"))

    def build_or_load_index(
        self,
        file_path: str,
        force_rebuild: bool = False,
        splitter_type: str = config.rag.get("splitter_type", "semantic"),
        batch_size: int = config.rag.get("batch_size", 250),
    ) -> bool:
        """
        Build a new index or load existing one.

        Args:
            file_path (str): Path to the PDF document.
            force_rebuild (bool): If True, rebuild even if index exists.
            splitter_type (str): Type of text splitter.
            batch_size (int): Batch size for embedding generation.

        Returns:
            bool: True if successful, False otherwise.
        """
        # If force rebuild or no existing index, build new one
        if force_rebuild or not self.index_exists():
            logger.info("Building new index...")
            self.build_index(file_path, splitter_type, batch_size)
            return self.vector_store is not None

        # Otherwise, load existing index
        logger.info("Loading existing index...")
        return self.load_index()

    def search(
        self, query: str, top_k: int = config.rag.get("top_k", 5)
    ) -> list[dict[str, Any]]:
        """
        Search the indexed documents (text, tables, images) for the given query.

        Args:
            query (str): The search query.
            top_k (int): Number of top results to return.

        Returns:
            list[dict[str, Any]]: List of results with content, metadata, score, and type.
        """
        if self.vector_store is None:
            logger.error(
                "Vector store is not initialized. Please build the index first."
            )
            return []

        try:
            results = self.vector_store.similarity_search_with_score(query, k=top_k)

            formatted_results = []
            for doc, score in results:
                doc_type = doc.metadata.get("type", "text")

                result = {
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": score,
                    "type": doc_type,
                }

                if doc_type == "table":
                    result["table_markdown"] = doc.metadata.get("table_markdown")
                elif doc_type == "image":
                    result["image_base64"] = doc.metadata.get("image_base64")

                formatted_results.append(result)

            logger.info(f"Found {len(formatted_results)} results for query: {query}")

            # Log breakdown by type
            num_text = sum(1 for r in formatted_results if r["type"] == "text")
            num_tables = sum(1 for r in formatted_results if r["type"] == "table")
            num_images = sum(1 for r in formatted_results if r["type"] == "image")
            logger.info(
                f"  - Text: {num_text}, Tables: {num_tables}, Images: {num_images}"
            )

            return formatted_results

        except Exception as e:
            logger.error(f"Error searching documents for query '{query}': {e}")
            return []

    def _build_multimodal_context(
        self,
        retrieved_docs: list,
        table_format: str = config.rag.get("table_format", "markdown"),
        include_images: bool = config.rag.get("include_images", True),
    ) -> str:
        """
        Build context string combining text chunks, tables, and images from metadata.

        Args:
            retrieved_docs: Retrieved documents (text + tables + images)
            table_format: Format for tables ('markdown', 'csv')
            include_images: Whether to include image descriptions

        Returns:
            Formatted context string
        """
        context_parts = []
        text_count = 0
        table_count = 0
        image_count = 0

        for doc in retrieved_docs:
            doc_type = doc.metadata.get("type", "text")

            if doc_type == "table":
                # This is a table document - extract from metadata
                table_count += 1

                context_parts.append(f"\n{'=' * 60}")
                context_parts.append(f"[Table {table_count}] {doc.page_content}")
                context_parts.append(
                    f"Page: {doc.metadata.get('page')}, "
                    f"Section: {doc.metadata.get('section')}, "
                    f"Rows: {doc.metadata.get('num_rows')}, "
                    f"Columns: {doc.metadata.get('num_cols')}"
                )
                context_parts.append(f"{'=' * 60}\n")

                if table_format == "csv":
                    table_str = doc.metadata.get("table_csv", "")
                elif table_format == "markdown":
                    table_str = doc.metadata.get("table_markdown", "")
                else:
                    table_str = doc.metadata.get("table_markdown", "")

                context_parts.append(table_str)

                # Add context if available
                if doc.metadata.get("context"):
                    context_parts.append(f"\nContext: {doc.metadata['context']}")

            elif doc_type == "image" and include_images:
                # This is an image document - extract from metadata
                image_count += 1

                context_parts.append(f"\n{'=' * 60}")
                context_parts.append(f"[Image {image_count}] {doc.page_content}")
                context_parts.append(
                    f"Page: {doc.metadata.get('page')}, "
                    f"Section: {doc.metadata.get('section')}, "
                    f"Size: {doc.metadata.get('width')}x{doc.metadata.get('height')}"
                )
                context_parts.append(f"{'=' * 60}\n")

                # Add context if available
                if doc.metadata.get("context"):
                    context_parts.append(f"Context: {doc.metadata['context']}")

            else:
                # Regular text chunk
                text_count += 1
                context_parts.append(f"[Text Source {text_count}]\n{doc.page_content}")

        logger.info(
            f"Built context with {text_count} text chunks, {table_count} tables, and {image_count} images"
        )
        return "\n\n".join(context_parts)

    def _prepare_multimodal_contents(
        self,
        docs: list,
        question: str,
        include_actual_images: bool = True,
        table_format: str = "markdown",
    ) -> list:
        """
        Prepare contents for Gemini API including text, tables, and images.

        Args:
            docs: Retrieved documents
            question: User question
            include_actual_images: Whether to include actual image data (base64)
            table_format: Format for tables

        Returns:
            Contents list for Gemini API with text and optionally inline images
        """
        # Build text context (text + tables + image descriptions)
        text_context = self._build_multimodal_context(
            docs, table_format=table_format, include_images=True
        )

        # Retrieve prompt
        prompt_text = prompt_loader.get_multimodal_prompt(
            context=text_context, question=question
        )

        # Start with text content
        contents = [{"role": "user", "parts": [{"text": prompt_text}]}]

        # Add images as inline data if requested
        if include_actual_images:
            image_parts = []
            for doc in docs:
                if doc.metadata.get("type") == "image":
                    image_b64 = doc.metadata.get("image_base64")
                    image_format = doc.metadata.get("format", "png")

                    if image_b64:
                        image_parts.append(
                            {
                                "inline_data": {
                                    "mime_type": f"image/{image_format}",
                                    "data": image_b64,
                                }
                            }
                        )

            # Add image parts to the user message
            if image_parts:
                contents[0]["parts"].extend(image_parts)
                logger.info(f"Added {len(image_parts)} images to the request")

        return contents

    def query_multimodal_rag(
        self,
        question: str,
        top_k: int = config.rag.get("top_k", 5),
        model: str = config.rag.get("model_name", "gemini-2.5-flash"),
        temperature: float = config.rag.get("temperature", 0.0),
        max_output_tokens: int = config.rag.get("max_tokens", 3000),
        table_format: str = config.rag.get("tables_format", "markdown"),
        include_actual_images: bool = config.rag.get("include_images", True),
    ) -> str:
        """
        Query documents using multimodal RAG with tables and images stored in metadata.

        Args:
            question (str): Question to ask
            top_k (int): Number of documents to retrieve
            model (str): Model to use
            temperature (float): Temperature for response generation
            max_output_tokens (int): Maximum output tokens
            table_format (str): Format for tables ('markdown', 'csv')
            include_actual_images (bool): Whether to include actual image data

        Returns:
            str: The answer
        """
        if self.vector_store is None:
            return "Error: Vector store not initialized."

        logger.info(f"Multimodal query with images (metadata): {question}")

        try:
            # Retrieve relevant documents (text + tables + images)
            # Use similarity_search to get Document objects directly
            docs = self.vector_store.similarity_search(question, k=top_k)

            logger.info(f"Retrieved {len(docs)} documents")

            # Count document types
            num_tables = sum(1 for doc in docs if doc.metadata.get("type") == "table")
            num_images = sum(1 for doc in docs if doc.metadata.get("type") == "image")
            num_text = len(docs) - num_tables - num_images

            logger.info(f"  - Text chunks: {num_text}")
            logger.info(f"  - Tables: {num_tables}")
            logger.info(f"  - Images: {num_images}")

            # Prepare multimodal contents
            # If we have actual images and are configured to use them
            if include_actual_images and num_images > 0:
                contents = self._prepare_multimodal_contents(
                    docs,
                    question,
                    include_actual_images=True,
                    table_format=table_format,
                )
                logger.info(f"Including {num_images} actual images in the request")
            else:
                # Text-only mode (just descriptions)
                text_context = self._build_multimodal_context(
                    docs, table_format=table_format, include_images=True
                )

                if hasattr(prompt_loader, "get_multimodal_prompt"):
                    prompt_text = prompt_loader.get_multimodal_prompt(
                        context=text_context, question=question
                    )
                else:
                    prompt_text = (
                        f"Answer the question based on the following context containing text, tables, and images.\n\n"
                        f"Context:\n{text_context}\n\n"
                        f"Question: {question}"
                    )

                contents = prompt_text

            # Generate response
            response = self.client.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                    safety_settings=SAFETY_SETTINGS,
                ),
            )

            answer = response.text
            if not answer:
                logger.warning("Received empty answer from the model.")
                return "No answer generated."
            
            logger.info("Multimodal query with images completed successfully")
            return answer

        except Exception as e:
            logger.error(f"Error during multimodal query with images: {str(e)}")
            return f"Error processing request: {str(e)}"


# Initialize the global instance
document_search_tool = DocumentSearchTool(
    index_path=config.loader.get("index_path", "faiss_index")
)


# Function 1: Retrieval Only
def search_documents(
    query: str,
    num_results: int = config.rag.get("top_k", 5),
    include_images: bool = config.rag.get("include_images", True),
) -> str:
    """
    Tool function to search documents (text, tables, images) without generating an answer.

    Args:
        query (str): The search query.
        num_results (int): Number of top results to return.
        include_images (bool): Whether to include images (base64) in the results.

    Returns:
        str: Formatted search results.
    """
    if document_search_tool is None:
        logger.error("DocumentSearchTool is not initialized.")
        return "Error: Search tool not initialized."

    try:
        results = document_search_tool.search(query, top_k=num_results)

        if not results:
            logger.warning("No results found for the query.")
            return "No relevant documents found."

        formatted_output = f"Found {len(results)} relevant documents:\n\n"

        for i, result in enumerate(results, 1):
            doc_type = result["type"]
            score = result["score"]

            if doc_type == "text":
                formatted_output += f"--- Text Document {i} (Score: {score:.4f}) ---\n"
                formatted_output += f"{result['content']}\n"

            elif doc_type == "table":
                formatted_output += f"--- Table {i} (Score: {score:.4f}) ---\n"
                formatted_output += f"Summary: {result['content']}\n"
                formatted_output += f"Page: {result['metadata'].get('page')}\n"
                formatted_output += (
                    f"Size: {result['metadata'].get('num_rows')}x"
                    f"{result['metadata'].get('num_cols')}\n"
                )
                if result.get("table_markdown"):
                    formatted_output += f"\nTable Data:\n{result['table_markdown']}\n"

            elif doc_type == "image":
                formatted_output += f"--- Image {i} (Score: {score:.4f}) ---\n"
                formatted_output += f"Description: {result['content']}\n"
                formatted_output += f"Page: {result['metadata'].get('page')}\n"
                formatted_output += (
                    f"Size: {result['metadata'].get('width')}x"
                    f"{result['metadata'].get('height')}\n"
                )
                if include_images and result.get("image_base64"):
                    formatted_output += f"\nImage (base64): {result['image_base64']}\n"

            formatted_output += "\n"

        return formatted_output

    except Exception as e:
        return f"Error searching documents: {str(e)}"


# Function 2: Retrieval and Generation
def query_documents_with_answer(
    query: str,
    num_results: int = config.rag.get("top_k", 5),
    include_images: bool = config.rag.get("include_images", True),
) -> str:
    """
    Tool function to search documents and generate an answer using the retrieved context.

    Args:
        query (str): The user's question.
        num_results (int): Number of top results to retrieve.
        include_images (bool): Whether to use images in the generation.

    Returns:
        str: Generated answer based on the retrieved documents.
    """
    if document_search_tool is None:
        logger.error("DocumentSearchTool is not initialized.")
        return "Error: Search tool not initialized."

    return document_search_tool.query_multimodal_rag(
        question=query, top_k=num_results, include_actual_images=include_images
    )
