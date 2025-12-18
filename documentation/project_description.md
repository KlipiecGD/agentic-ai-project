# Autonomous Research Agent (ADK + Gemini)

![alt text](/images/architecture.png)

This project is an advanced autonomous research agent built using the **Google Agent Development Kit (ADK)** and **Gemini**.

The system represents the culmination of a multi-phase development process, resulting in an agent that can **Plan, Execute, Critique, Refine, and Generate Content**. It integrates Multimodal RAG, external tools, Agent-to-Agent (A2A) collaboration, and structured content generation (Canvas).

## 🚀 Key Features

  * **Advanced Multimodal RAG:**
      * **Semantic Chunking:** Uses embedding-based splitting for better context.
      * **Table & Image Analysis:** Extracts tables and images, generating LLM-based descriptions and summaries to make non-textual data searchable.
  * **Multi-Tool Capabilities:**
      * **Financial Data (MCP):** Connects to a Dockerized **Model Context Protocol** server to fetch real-time stock, crypto, and currency data.
      * **Web Search:** Google Search integration for broad information retrieval.
  * **Agent-to-Agent (A2A):**
      * Delegates specialized news search tasks to a remote "News Search Agent" via ADK's A2A protocol.
  * **Autonomous Refinement (Critique Loop):**
      * Self-correcting architecture: The agent generates a draft, critiques it (0-1.0 score), and iteratively refines the answer to fill gaps before presenting it to the user.
  * **Content Generation (Canvas):**
      * Specialized sub-agents structure gathered data into polished artifacts (reports, summaries, code) with formatted output.

## 🛠️ Tech Stack

  * **LLM:** Gemini 2.5 Flash or newer versions (Gemini Pro recommended for Orchestrator approach)
  * **Framework:** Google ADK (Agent Development Kit)
  * **Vector Store:** FAISS
  * **Protocol:** Model Context Protocol (MCP)
  * **UI:** Streamlit
  * **Infrastructure:** Docker, Google Cloud Platform

-----

## 📂 Project Structure

```text
├── documents/                          # Source PDFs for RAG
├── src/
│   ├── agent_structure/                # Agent definitions
│   │   ├── main_agent.py               # Central agent factory
│   │   ├── canvas_agent.py             # Content generation agents
│   │   ├── critique_agent/  
│   │   │   ├── critique_agent.py        # Critique agent definition
│   │   │   └── critique_utils.py        # Critique logic and rules
│   │   ├── financial_data_tool.py       # MCP Client
│   │   ├── document_search_tool.py      # RAG tool
│   │   ├── web_search_agent.py          # Google Search agent
│   │   ├── planner_agent.py             # Planning logic
│   │   ├── synthesizer_agent.py         # Response synthesis logic
│   │   └── remote_a2a/news_search_agent/  # Remote News Agent server
│   │       ├── agent.json               # News Search Agent card
│   │       └── agent.py                 # News Search Agent definition
│   ├── client/                          # Vertex AI client setup
│   ├── config/                          # Configuration handling (YAML loading)
│   ├── document_loader/                 # PDF loaders (PyMuPDF, PDFMiner, etc.)
│   ├── instructions/                    # System prompts for all agents
│   ├── logging_utils/                   # centralized logging configuration
│   ├── preprocessing/                   # RAG pipeline components
│   │   ├── images_extractor.py
│   │   ├── tables_extractor.py
│   │   ├── semantic_text_splitter.py
│   │   └── metadata_modification.py
│   ├── prompts/                        # Prompts for image/table descriptions
│   ├── structured_output/              # Pydantic models for structured responses
│   │   ├── canvas.py
│   │   └── critique_response.py
│   └── ui/                             # Streamlit streaming utilities
├── app/
│   ├── app.py                          # App with one main agent
│   ├── app_structured.py               # App with orchestrator agent with planner and synthesizer
│   └── shared_ui.py                    # Shared Streamlit UI components
│
├── agents/
│   ├── single_agent/                   # Single main agent for google ADK web interface
│   │   └── agent.py
│   └── orchestrator_agent/             # Orchestrator agent for google ADK web interface
│       └── agent.py
├── README.md                           # Project overview
├── documentation/                      # Project documentation
└── requirements.txt                    # Project dependencies
```


## 🧠 Architecture Highlights

### Multimodal Preprocessings

  * **Tables:** Converted to Markdown with LLM-generated summaries for semantic retrieval.
  * **Images:** Processed via `unstructured` and Gemini Vision model to create text descriptions for vector indexing.

---

### Family of Agents for Data Gathering
The system employs specialized sub-agents to handle distinct data sources, ensuring modularity and specialized handling of different information types.

* **Websearch Agent:**
A dedicated `LlmAgent` that wraps the standard `Google Search` tool. It is optimized to interpret user queries and perform targeted web searches to retrieve up-to-date public information that is not available in the static document set.
* **Financial Data Agent:**
This agent demonstrates the **Model Context Protocol (MCP)** integration. It connects to a Dockerized MCP server (`mcp/fetch`) to execute secure, sandboxed requests for real-time financial data, including stock tickers, cryptocurrency prices, and currency exchange rates.
* **A2A News Agent:**
Implements the **Agent-to-Agent (A2A)** pattern. Unlike local sub-agents, this is a `RemoteA2aAgent` running as a separate microservice (on port 8001). The main agent delegates news-specific research tasks to it, demonstrating decentralized agent collaboration.
* **Canvas Agents:**
A two-step workflow for generating structured content:
1. **Canvas Preparation Agent:** Prepares and organizes gathered information into a coherent structure.
2. **Canvas Agent:** Takes the prepared data and generates polished artifacts (e.g., Markdown reports, HTML, code) using the strict `CanvasResponse` schema.



### Criticizer Agent

The **Critique Agent** acts as a quality assurance layer. Instead of unstructured feedback, it uses a Pydantic model (`CritiqueResponse`) to return a detailed structured evaluation containing:

* **Dimensional Scoring:** Evaluates the response across four key dimensions (rated 0-10):
    * **Completeness:** Does it address all aspects of the query?
    * **Relevance:** Is it aligned with the user's intent?
    * **Clarity:** Is the structure and language clear?
    * **Depth:** Is the level of detail sufficient?
* **Gap Analysis:** Identifies specific missing information, categorized by severity (**Critical**, **Medium**, **Low**).

**Deterministic Decision Making (Main Agent Workflow):**
To ensure consistent behavior, the **Main Agent** explicitly calls specialized helper tools to process the Critique Agent's output:
* **Quality Calculation:** The Main Agent calls `calculate_quality_score` to compute a weighted average of the dimensional scores, producing a final Quality Score (0.0–1.0).
* **Refinement Logic:** The Main Agent calls `decide_refinement` to evaluate specific rules (e.g., "Any critical gap triggers retry", "Score < 0.8 triggers retry") and strictly determine if the **Refinement Loop** should be activated.s

## Two approaches
The project implements two distinct architectural patterns for agent orchestration.

### Main Agent `app/app_single.py`

![alt text](/images/main_agent.png)

This approach uses a single "Super Agent" that has direct access to all tools (Document Search, Web Search, Financial Data, A2A, Canvas, Critique).§ It relies on complex system instructions to manage the decision-making process, tool selection, and the critique-refinement loop internally within a single context window.

### Orchestrator Agent `app/app_orchestrator.py` 

![alt text](/images/orchestrator_agent.png)

This approach separates concerns by implementing a **Planner-Executor** pattern. The Main Agent acts strictly as an orchestrator that follows a generated plan.

**IMPORTANT:** For this architecture, it is highly recommended to use Gemini 2.5 Pro or newer model. To read more check [issues.md](/documentation/issues.md)

#### Planner Agent 
A strategic agent that does not execute tasks but analyzes user requests to generate a step-by-step execution plan. It identifies dependencies and determines which tools should be used for each step.

#### Synthesizer Agent
Responsible for the final integration layer. It aggregates outputs from the various execution steps (RAG results, web search data, financial metrics), resolves conflicts, and formats the coherent final response before it is sent to the Critic for validation.

To read read more about roles of each agent check [agents_roles.md](/documentation/agents_roles.md)

To compare both approaches check [comparison.md](/documentation/comparison.md)

