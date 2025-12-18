# Agentic AI System Roles

![alt text](/images/architecture.png)

This document outlines the distinct roles and responsibilities of each AI agent within the Agentic AI architecture. The system is composed of four primary agents: the Planner Agent, the Synthesizer Agent, the Critique Agent, and the Orchestrator. Each agent has a specialized function that contributes to the overall workflow of processing user requests.

## 1. The Planner Agent
**Function:** Acts as the strategic engine. It does not execute tasks; it maps out *how* they should be executed.

* **Decomposition:** Takes an abstract user request and breaks it into atomic, executable steps (sub-tasks).
* **Dependency Mapping:** Identifies the logical sequence. Determines the execution order based on which tasks depend on the outputs of others.
* **Tool Selection:** Assigns specific steps to the most appropriate "Worker" agent or tool (e.g., document search, web search, financial data tool, canvas generation).
* **Refinement Looping:** Based on feedback from the Critique agent, it can revise the plan to address identified gaps or errors.

## 2. The Synthesizer Agent
**Function:** Acts as the integration layer. It transforms raw, fragmented data from multiple workers into a single, cohesive user response.

* **Aggregation:** Collects outputs from disparate sources  into a single context window.
* **Deduplication:** Merges overlapping information. If two agents find the same fact, the Synthesizer ensures it is stated only once.
* **Conflict Resolution:** Evaluates contradicting data points between workers (checking timestamps or source credibility) to decide which is "true.".
* **UX Formatting:** Applies the final tone, style, and format  requested by the user.

## 3. The Critique Agent
**Function:** Assesses the completeness of the Synthesizer's output before it is returned to the user.

* **Fact Validation:** Checks if the Worker's output is actually supported by the retrieved evidence or data. **Important**: It does not check for factual accuracy - only whether the response is backed by the provided information.
* **Gap Analysis:** Identifies missing pieces of information that are critical to fully answering the user's original query.
* **Clarity and Coherence Check:** Ensures the response flows logically and is easy to understand.
* **Constraint Enforcement:** Ensures the output strictly adheres to safety guidelines and system prompts.
* **Reflexion Looping:** Provides specific, actionable feedback to the Worker agent to trigger a self-correction retry, rather than just failing the task.

## 4. The Orchestrator (Executor)
**Function:** Acts as the runtime environment and state manager. It is the code-based logic that connects the LLM agents.

* **State Management:** Maintains the "Global State," including the conversation history, current plan status, and variable context.
* **Traffic Routing:** Moves data between agents.
* **Control Flow:** Implements the logic loops (While/If). It decides when to retry a step (based on Critic feedback) and when to stop to prevent infinite loops.
* **Exception Handling:** Catches low-level system errors (API timeouts, tool crashes) and decides whether to retry the request or escalate to the Planner.
