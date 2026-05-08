from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List, Optional
import os
import logging
from graph.state import State

logger = logging.getLogger(__name__)

# Output schema for structured extraction
class ParsedRequirement(BaseModel):
    actors: List[str] = Field(description="Types of users or systems involved")
    actions: List[str] = Field(description="Primary actions to be performed")
    validations: List[str] = Field(description="Business rules and validations to check")
    edge_conditions: List[str] = Field(description="Potential edge cases or boundary conditions")
    entities: List[str] = Field(description="Data entities or APIs involved")

def process_requirements(state: State) -> State:
    """
    Agent node to extract structured requirements from raw user stories.
    """
    logger.info("Executing Requirement Understanding Agent")

    user_story = state.get("user_story", "")

    # Initialize LLM
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        api_key=os.getenv("OPENAI_API_KEY", "dummy-key")
    )

    # Enforce structured output
    structured_llm = llm.with_structured_output(ParsedRequirement)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert QA Engineer. Analyze the user story and extract structured requirements. Identify actors, actions, validations, edge conditions, and entities involved."),
        ("human", "User Story:\n{user_story}")
    ])

    chain = prompt | structured_llm

    try:
        if os.getenv("OPENAI_API_KEY") == "dummy-key" or not os.getenv("OPENAI_API_KEY"):
            # Mock response for testing without API key
            logger.warning("Using dummy API key. Returning mock data.")
            result_dict = {
                "actors": ["User"],
                "actions": ["Login"],
                "validations": ["Valid credentials"],
                "edge_conditions": ["Empty password"],
                "entities": ["UserAuth"]
            }
        else:
            result = chain.invoke({"user_story": user_story})
            result_dict = result.dict()

        return {"parsed_requirements": result_dict}
    except Exception as e:
        logger.error(f"Error in requirement extraction: {str(e)}")
        return {"parsed_requirements": {"error": str(e), "actors": [], "actions": [], "validations": [], "edge_conditions": [], "entities": []}}