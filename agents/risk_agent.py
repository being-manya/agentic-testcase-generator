from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List
import os
import logging
from graph.state import State
import json

logger = logging.getLogger(__name__)

class RiskAnalysisResult(BaseModel):
    risk_score: int = Field(description="Overall risk score from 1 to 10")
    high_risk_flows: List[str] = Field(description="Identified high-risk or sensitive flows")
    coverage_gaps: List[str] = Field(description="Missing test coverage areas")
    recommendations: List[str] = Field(description="Actionable recommendations to mitigate risks")
    security_concerns: List[str] = Field(description="Potential security or race-condition issues")

def analyze_risks(state: State) -> State:
    """
    Agent node to perform risk analysis on generated scenarios and requirements.
    """
    logger.info("Executing Risk Analysis Agent")

    reqs = state.get("parsed_requirements", {})
    scenarios = state.get("generated_scenarios", [])

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.2,
        api_key=os.getenv("OPENAI_API_KEY", "dummy-key")
    )

    structured_llm = llm.with_structured_output(RiskAnalysisResult)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a Lead QA and Security Analyst. Analyze the requirements and current test scenarios to identify coverage gaps, security concerns, and overall risk."),
        ("human", "Requirements:\n{reqs}\n\nGenerated Scenarios:\n{scenarios}")
    ])

    chain = prompt | structured_llm

    try:
        if os.getenv("OPENAI_API_KEY") == "dummy-key" or not os.getenv("OPENAI_API_KEY"):
            mock_data = {
                "risk_score": 5,
                "high_risk_flows": ["Mock flow"],
                "coverage_gaps": ["None"],
                "recommendations": ["Review code"],
                "security_concerns": ["None"]
            }
            return {"risk_analysis": mock_data}

        result = chain.invoke({
            "reqs": json.dumps(reqs),
            "scenarios": json.dumps([s.get('title') for s in scenarios])
        })

        return {"risk_analysis": result.dict()}

    except Exception as e:
        logger.error(f"Error in risk analysis: {str(e)}")
        return {"risk_analysis": {"error": str(e)}}