import os
os.environ["GEMINI_API_KEY"] = "test-key"
os.environ["APP_API_KEY"] = "test-secret"

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "healthy"}

def test_unauthorized_agent_call():
    res = client.post("/agent/run", json={"goal": "Check PUMP-101"})
    assert res.status_code in (401, 422)
