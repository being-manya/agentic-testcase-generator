from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List
import os
import logging
from graph.state import State
import json

logger = logging.getLogger(__name__)

class PyTestScript(BaseModel):
    filename: str = Field(description="Name of the file, e.g., test_positive.py")
    code: str = Field(description="The complete, executable PyTest code including imports and fixtures")

class GeneratedFiles(BaseModel):
    files: List[PyTestScript]

def generate_pytest(state: State) -> State:
    """
    Agent node to convert deduplicated scenarios into executable PyTest scripts.
    """
    logger.info("Executing PyTest Generation Agent")

    scenarios = state.get("deduplicated_scenarios", [])
    if not scenarios:
        scenarios = state.get("generated_scenarios", [])

    llm = ChatOpenAI(
        model="gpt-4o", # Better at coding
        temperature=0.1,
        api_key=os.getenv("OPENAI_API_KEY", "dummy-key")
    )

    structured_llm = llm.with_structured_output(GeneratedFiles)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an Expert SDET. Generate executable PyTest scripts based on the provided scenarios.
        Rules:
        - Organize tests logically into test_positive.py, test_negative.py, test_edge_cases.py.
        - Include necessary imports (pytest, requests, etc.).
        - Use fixtures where appropriate.
        - Write mock assertions that can actually run.
        - Ensure syntactically correct Python code."""),
        ("human", "Test Scenarios:\n{scenarios}")
    ])

    chain = prompt | structured_llm

    try:
        if os.getenv("OPENAI_API_KEY") == "dummy-key" or not os.getenv("OPENAI_API_KEY"):
            # Mock code
            mock_code = """import pytest

def test_mock_positive():
    assert True
"""
            files = [{"filename": "test_positive.py", "code": mock_code}]
            return {"generated_pytest_code": files}

        result = chain.invoke({"scenarios": json.dumps(scenarios, indent=2)})
        files = [f.dict() for f in result.files]

        # Save to disk
        output_dir = os.getenv("GENERATED_TESTS_DIR", "./generated_tests")
        os.makedirs(output_dir, exist_ok=True)

        for f in files:
            file_path = os.path.join(output_dir, f["filename"])
            with open(file_path, "w") as code_file:
                code_file.write(f["code"])
            logger.info(f"Saved generated test to {file_path}")

        return {"generated_pytest_code": files}

    except Exception as e:
        logger.error(f"Error generating PyTest code: {str(e)}")
        return {"generated_pytest_code": []}