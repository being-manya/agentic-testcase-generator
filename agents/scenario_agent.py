from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List, Optional
import os
import logging
from graph.state import State
import json

logger = logging.getLogger(__name__)

class TestCase(BaseModel):
    id: str = Field(description="Unique identifier (e.g., TC-001)")
    title: str = Field(description="Clear, descriptive title")
    test_type: str = Field(description="Positive, Negative, or Edge Case")
    priority: str = Field(description="High, Medium, or Low")
    preconditions: List[str] = Field(description="Setup steps required")
    steps: List[str] = Field(description="Execution steps")
    expected_results: str = Field(description="What should happen")
    risk_level: str = Field(description="High, Medium, or Low")
    tags: List[str] = Field(description="Tags like 'security', 'API', 'UI'")

class ScenarioList(BaseModel):
    scenarios: List[TestCase]

def generate_scenarios(state: State) -> State:
    """
    Agent node to generate comprehensive test scenarios based on parsed requirements and retrieved context.
    """
    logger.info("Executing Scenario Generation Agent")

    parsed_reqs = state.get("parsed_requirements", {})
    context = state.get("retrieved_context", [])

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=os.getenv("OPENAI_API_KEY", "dummy-key")
    )

    structured_llm = llm.with_structured_output(ScenarioList)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert SDET. Generate comprehensive test scenarios including positive, negative, and edge cases.
        Use the provided requirements and historical context. Output must be strictly JSON matching the requested schema."""),
        ("human", "Requirements:\n{requirements}\n\nHistorical Context:\n{context}")
    ])

    chain = prompt | structured_llm

    try:
        if os.getenv("OPENAI_API_KEY") == "dummy-key" or not os.getenv("OPENAI_API_KEY"):
            logger.warning("Using dummy API key. Returning mock scenarios.")
            mock_data = {
                "scenarios": [
                    {
                        "id": "TC-001",
                        "title": "Mock Positive Test",
                        "test_type": "Positive",
                        "priority": "High",
                        "preconditions": ["System ready"],
                        "steps": ["Step 1"],
                        "expected_results": "Success",
                        "risk_level": "Low",
                        "tags": ["mock"]
                    }
                ]
            }
            return {"generated_scenarios": mock_data["scenarios"]}

        result = chain.invoke({
            "requirements": json.dumps(parsed_reqs, indent=2),
            "context": json.dumps(context, indent=2)
        })

        # Convert Pydantic objects to dicts for state
        scenarios = [s.dict() for s in result.scenarios]
        return {"generated_scenarios": scenarios}

    except Exception as e:
        logger.error(f"Error generating scenarios: {str(e)}")
        return {"generated_scenarios": []}