# Agentic Testcase Generator 🤖

An enterprise-grade, multi-agent AI native QA automation system built with **LangGraph**, **OpenAI APIs**, **ChromaDB**, **FastAPI**, and **PyTest**.

## Overview
This system takes a plain-English user story or requirement and autonomously designs, deduplicates, generates, and executes an entire suite of PyTest automated tests. It learns from past failures by storing generated scenarios and bug summaries into vector memory, improving over time.

## System Architecture

```text
User Input
    │
    ▼
┌───────────────────────┐
│ Requirement Agent     │ Extracts structured entities, actors, validations.
└──────────┬────────────┘
    │
    ▼
┌───────────────────────┐
│ Memory Retrieval (RAG)│ Retrieves similar historical tests/bugs via ChromaDB.
└──────────┬────────────┘
    │
    ▼
┌───────────────────────┐
│ Scenario Generator    │ Creates positive, negative, edge-case scenarios (JSON).
└──────────┬────────────┘
    │
    ▼
┌───────────────────────┐
│ Risk Analysis Agent   │ Identifies coverage gaps & security risks.
└──────────┬────────────┘
    │
    ▼
┌───────────────────────┐
│ Deduplication Agent   │ Removes redundant tests via Semantic Similarity.
└──────────┬────────────┘
    │
    ▼
┌───────────────────────┐
│ PyTest Generator      │ Converts JSON scenarios to executable Python code.
└──────────┬────────────┘
    │
    ▼
┌───────────────────────┐
│ Test Execution Engine │ Runs pytest programmatically & captures XML/HTML reports.
└──────────┬────────────┘
    │
    ▼
┌───────────────────────┐
│ Failure Analysis      │ Analyzes traceback logs to generate plain-English summaries.
└──────────┬────────────┘
    │
    ▼
┌───────────────────────┐
│ Memory Storage        │ Saves generated knowledge back into Vector DB.
└───────────────────────┘
```

## Features
- **Multi-Agent Orchestration**: Managed by LangGraph for robust, retryable state flows.
- **RAG / Vector Memory**: Powered by ChromaDB and SentenceTransformers for local embeddings.
- **Intelligent Deduplication**: Uses cosine similarity to merge redundant tests and optimize test suites.
- **Self-Executing**: Programmatically triggers pytest on the generated scripts and captures results.
- **Plain-English Debugging**: Uses LLMs to analyze execution logs and provide non-technical summaries of what broke.

## Tech Stack
- **AI/Agents:** LangGraph, LangChain, OpenAI
- **Memory/RAG:** ChromaDB, SentenceTransformers
- **Backend API:** FastAPI, Pydantic, Uvicorn
- **Testing Engine:** PyTest, PyTest-HTML
- **Frontend UI:** Streamlit
- **DevOps:** Docker, Docker Compose, GitHub Actions

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repo_url>
   cd agentic-testcase-generator
   ```

2. **Configure Environment**
   Copy the example environment file and add your API keys.
   ```bash
   cp .env.example .env
   # Edit .env and set your OPENAI_API_KEY
   ```

3. **Run via Docker Compose (Recommended)**
   ```bash
   docker-compose up --build
   ```
   - API available at: `http://localhost:8000`
   - UI available at: `http://localhost:8501`

4. **Local Setup (Alternative)**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn api.app:app --reload
   # In a separate terminal:
   streamlit run ui/streamlit_app.py
   ```

## API Usage

**POST `/generate-testcases`**

```bash
curl -X POST "http://localhost:8000/generate-testcases" \
     -H "Content-Type: application/json" \
     -d '{
           "user_story": "As a user, I want to login with my email and password."
         }'
```

## Future Roadmap
- Human-in-the-loop approval before executing code.
- Jira / Confluence direct ingestion.
- Playwright integration for UI automation.

---
*Developed for demonstrating advanced Agentic AI workflows in QA Automation.*