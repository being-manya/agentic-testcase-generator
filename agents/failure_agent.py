from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List, Optional
import os
import logging
from graph.state import State

logger = logging.getLogger(__name__)

class FailureSummary(BaseModel):
    summary: str = Field(description="Plain English summary of what failed")
    probable_root_cause: str = Field(description="Likely reason for the failure")
    impacted_modules: List[str] = Field(description="Modules or components affected")
    debugging_suggestions: List[str] = Field(description="Actionable steps for developers to fix the issue")
    severity: str = Field(description="Critical, High, Medium, or Low")

def analyze_failures(state: State) -> State:
    """
    Agent node to analyze PyTest execution logs and provide a plain-English summary.
    """
    logger.info("Executing Failure Analysis Agent")

    logs = state.get("execution_logs", "")
    failed_tests = state.get("failed_tests", [])
    status = state.get("execution_status", "unknown")

    if status == "success" or not logs or not failed_tests:
        logger.info("No failures to analyze.")
        return {"failure_summary": {}}

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.2,
        api_key=os.getenv("OPENAI_API_KEY", "dummy-key")
    )

    structured_llm = llm.with_structured_output(FailureSummary)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a Lead QA Engineer communicating with PMs and Developers.
        Analyze the provided PyTest logs and summarize the failures in plain English.
        Provide root cause analysis, impacted modules, severity, and debugging steps."""),
        ("human", "Execution Status: {status}\nFailed Tests: {failed}\n\nPyTest Logs:\n{logs}")
    ])

    chain = prompt | structured_llm

    try:
        if os.getenv("OPENAI_API_KEY") == "dummy-key" or not os.getenv("OPENAI_API_KEY"):
            mock_summary = {
                "summary": "Tests failed due to mock configuration.",
                "probable_root_cause": "Dummy API key used.",
                "impacted_modules": ["Mock Module"],
                "debugging_suggestions": ["Provide real API key"],
                "severity": "Low"
            }
            return {"failure_summary": mock_summary}

        result = chain.invoke({
            "status": status,
            "failed": ", ".join(failed_tests),
            # Truncate logs if they are too long to fit in context window
            "logs": logs[-4000:] if len(logs) > 4000 else logs
        })

        return {"failure_summary": result.dict()}

    except Exception as e:
        logger.error(f"Error analyzing failures: {str(e)}")
        return {"failure_summary": {"error": str(e)}}