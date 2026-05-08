from langgraph.graph import StateGraph, START, END
from graph.state import State
from agents.requirement_agent import process_requirements
from agents.scenario_agent import generate_scenarios
from agents.risk_agent import analyze_risks
from agents.dedup_agent import deduplicate_scenarios
from agents.pytest_agent import generate_pytest
from execution.run_pytest import execute_tests
from agents.failure_agent import analyze_failures
from memory.retrieval import get_retrieval_service
import logging

logger = logging.getLogger(__name__)

def memory_retrieval(state: State) -> State:
    """Retrieve similar historical test cases or bugs based on user story."""
    logger.info("Executing Memory Retrieval Node")
    retrieval_service = get_retrieval_service()
    story = state.get("user_story", "")

    if not story:
        return {"retrieved_context": []}

    context = retrieval_service.retrieve_similar(story, n_results=3)
    return {"retrieved_context": context}

def memory_storage(state: State) -> State:
    """Store generated scenarios and failures into vector memory for future learning."""
    logger.info("Executing Memory Storage Node")
    retrieval_service = get_retrieval_service()

    scenarios = state.get("deduplicated_scenarios", [])
    if not scenarios:
        scenarios = state.get("generated_scenarios", [])

    vector_ids = []

    # Store test cases
    for sc in scenarios:
        content = f"Title: {sc.get('title')}\nExpected: {sc.get('expected_results')}"
        v_id = retrieval_service.store_data("test_case", content, metadata={"id": sc.get("id"), "risk": sc.get("risk_level")})
        vector_ids.append(v_id)

    # Store failure summary if any
    failures = state.get("failure_summary", {})
    if failures and "summary" in failures:
        content = f"Failure: {failures.get('summary')}\nRoot Cause: {failures.get('probable_root_cause')}"
        v_id = retrieval_service.store_data("execution_failure", content, metadata={"severity": failures.get("severity")})
        vector_ids.append(v_id)

    return {"vector_ids": vector_ids}

def build_graph() -> StateGraph:
    """
    Builds the LangGraph orchestration workflow.
    """
    workflow = StateGraph(State)

    # Add nodes
    workflow.add_node("requirement_agent", process_requirements)
    workflow.add_node("memory_retrieval", memory_retrieval)
    workflow.add_node("scenario_generation", generate_scenarios)
    workflow.add_node("risk_analysis", analyze_risks)
    workflow.add_node("deduplication", deduplicate_scenarios)
    workflow.add_node("pytest_generation", generate_pytest)
    workflow.add_node("test_execution", execute_tests)
    workflow.add_node("failure_analysis", analyze_failures)
    workflow.add_node("memory_storage", memory_storage)

    # Define edges (linear flow)
    workflow.add_edge(START, "requirement_agent")
    workflow.add_edge("requirement_agent", "memory_retrieval")
    workflow.add_edge("memory_retrieval", "scenario_generation")
    workflow.add_edge("scenario_generation", "risk_analysis")
    workflow.add_edge("risk_analysis", "deduplication")
    workflow.add_edge("deduplication", "pytest_generation")
    workflow.add_edge("pytest_generation", "test_execution")
    workflow.add_edge("test_execution", "failure_analysis")
    workflow.add_edge("failure_analysis", "memory_storage")
    workflow.add_edge("memory_storage", END)

    # Compile
    app = workflow.compile()
    return app

# Singleton-like instance for API
compiled_workflow = build_graph()