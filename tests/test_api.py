import pytest
from fastapi.testclient import TestClient
from api.app import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_generate_testcases_empty():
    response = client.post("/generate-testcases", json={"user_story": "   "})
    assert response.status_code == 400

# We skip the full integration test by default if no API key is provided,
# but the app is configured to use mock data when OPENAI_API_KEY=dummy-key
def test_generate_testcases_mock():
    # Because our dummy keys are set up in the agents to return mock data
    response = client.post("/generate-testcases", json={"user_story": "Test story"})
    assert response.status_code == 200
    data = response.json()
    assert "requirements" in data
    assert "generated_scenarios" in data
    assert "risk_analysis" in data
    assert "generated_files" in data
    assert "execution_summary" in data
    assert "failure_analysis" in data