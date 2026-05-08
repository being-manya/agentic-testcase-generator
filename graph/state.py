from typing import TypedDict, List, Dict, Any

class State(TypedDict):
    """
    State object for the Agentic Testcase Generator orchestration graph.
    """
    user_story: str
    parsed_requirements: Dict[str, Any]
    retrieved_context: List[Dict[str, Any]]
    generated_scenarios: List[Dict[str, Any]]
    risk_analysis: Dict[str, Any]
    deduplicated_scenarios: List[Dict[str, Any]]
    generated_pytest_code: List[Dict[str, str]] # list of dicts with 'filename' and 'code'
    execution_logs: str
    failed_tests: List[str]
    failure_summary: Dict[str, Any]
    vector_ids: List[str]
    execution_status: str