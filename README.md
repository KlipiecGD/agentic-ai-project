# 🤖 Autonomous Research Agent (ADK + Gemini)

This project is an advanced autonomous research agent built using the **Google Agent Development Kit (ADK)** and **Gemini**.

It features a self-correcting architecture that can **Plan, Execute, Critique, and Refine** its own work. Key capabilities include:
* **Multimodal RAG:** Analyzes PDFs (text, tables, images) using semantic chunking.
* **External Tools:** Fetches real-time financial data (via MCP) and performs Google Searches.
* **Agent-to-Agent (A2A):** Delegates news research to a dedicated remote microservice.
* **Structured Output:** Generates polished reports and code using specialized "Canvas" agents.
* **Critique Loop:** Reviews and improves its own outputs iteratively.

For more details on architecture, roles, and comparisons of different approaches, see the documentation files in the `documentation/` folder.

---

## ⚙️ Configuration

1.  **Environment Variables:**
    Create a `.env` file in the root directory:

    ```env
    GOOGLE_GENAI_USE_VERTEXAI=TRUE
    GOOGLE_CLOUD_PROJECT=your-project-id
    GOOGLE_CLOUD_LOCATION=us-central1
    ```

2.  **Config YAML:**
    Review `src/config/config.yaml` to ensure that all paths and settings match your environment.

    **Note:** If you want to use a different pdf document you will need to modify some of the prompts and instructions in the agent structure files. Also text, tables and images extraction are tailored for the current document (IFC Annual Report 2024) because of its specific formatting, so you may need to adjust that as well.

    You can also modify critique parameters such as thresholds and max iterations to suit your needs.
---

## 🚀 How to Run

To launch the complete system (RAG + Web + MCP + Canvas + Critique + A2A), follow these steps:

### Prerequisites

1.  **Docker:** Ensure Docker is running (required for the Financial MCP tool).
2.  **Dependencies:** Install python packages: `pip install -r requirements.txt`.

### Step 1: Start the Remote News Agent (A2A Server)

The main agent delegates news searches to this separate service. Open a terminal and run:

```bash
adk api_server --a2a --port 8001 src/agent_structure/remote_a2a
```

*Keep this terminal open.*

### Step 2: Run the Main Application

In a separate terminal, launch the agent interface:
```bash
streamlit run app/app_single.py
```

*(Note: Use `app/app_orchestrator.py` instead if you want to run the Planner/Orchestrator architecture variant).*

This will open the Streamlit UI where you can ask questions like:

* "What is IFC's main mission?" (Document RAG)
* "What is Google Agent Development Kit (ADK)?" (using Google Search)
* "What are the most active stocks today?" (Financial MCP)
* "Search for recent news about AI advancements." (A2A News Agent)
* "Generate a canvas summarizing the financial highlights." (Canvas Agent)

**Important:** The first run may take several minutes as document processing includes extracting tables and images and creating descriptions for them using Gemini.

## Run with ADK web interface - for development/debugging
Alternatively, you can run the agent using ADK's built-in web interface for easier debugging and to see tool calls:

```bash
adk api_server --port 8002 
```
**Note:** Run this command from the parent directory that contains agents: `agents/`.

Then open your browser and go to `http://localhost:8002`.

---

You can also run it in a terminal from the project root:

```bash
adk run agents/single_agent
```
or for orchestrator agent:

```bash
adk run agents/orchestrator_agent
```

