from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging
from graph.workflow import compiled_workflow

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Agentic Testcase Generator API",
    description="API for the AI-native QA automation system.",
    version="1.0.0"
)

class GenerateRequest(BaseModel):
    user_story: str

class GenerateResponse(BaseModel):
    requirements: dict
    retrieved_context: list
    generated_scenarios: list
    risk_analysis: dict
    generated_files: list
    execution_summary: dict
    failure_analysis: dict

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/generate-testcases", response_model=GenerateResponse)
def generate_testcases(request: GenerateRequest):
    logger.info(f"Received request to generate testcases for story of length {len(request.user_story)}")

    if not request.user_story.strip():
        raise HTTPException(status_code=400, detail="user_story cannot be empty.")

    try:
        # Initialize state
        initial_state = {"user_story": request.user_story}

        # Run the workflow
        # Using stream to get the final state, or just invoke
        final_state = compiled_workflow.invoke(initial_state)

        response = GenerateResponse(
            requirements=final_state.get("parsed_requirements", {}),
            retrieved_context=final_state.get("retrieved_context", []),
            generated_scenarios=final_state.get("deduplicated_scenarios", final_state.get("generated_scenarios", [])),
            risk_analysis=final_state.get("risk_analysis", {}),
            generated_files=final_state.get("generated_pytest_code", []),
            execution_summary={
                "status": final_state.get("execution_status", "unknown"),
                "failed_tests": final_state.get("failed_tests", [])
            },
            failure_analysis=final_state.get("failure_summary", {})
        )

        return response

    except Exception as e:
        logger.error(f"Error during workflow execution: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))