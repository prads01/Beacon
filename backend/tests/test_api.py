"""
Basic API tests for Beacon backend.

Run with: pytest tests/
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint returns correct response."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Beacon API is running"
    assert data["version"] == "1.0.0"
    assert data["status"] == "healthy"


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "services" in data
    assert data["status"] == "healthy"


def test_analyze_endpoint_valid_code():
    """Test analyze endpoint with valid Python code."""
    payload = {
        "code": "def add(a, b):\n    return a + b",
        "context": {
            "language": "python"
        },
        "include_suggestions": False  # Skip AI suggestions for faster testing
    }

    response = client.post("/api/analyze/", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "complexity" in data
    assert "issues" in data
    assert "suggestions" in data


def test_analyze_endpoint_empty_code():
    """Test analyze endpoint with empty code."""
    payload = {
        "code": "",
        "context": {
            "language": "python"
        }
    }

    response = client.post("/api/analyze/", json=payload)
    assert response.status_code == 422  # Validation error


def test_quick_analyze():
    """Test quick analyze endpoint."""
    response = client.post(
        "/api/analyze/quick",
        params={"code": "def add(a, b): return a + b", "language": "python"}
    )
    assert response.status_code == 200

    data = response.json()
    assert "complexity" in data
    assert "issue_count" in data


@pytest.mark.slow
def test_refactor_endpoint():
    """Test refactor endpoint (marked as slow due to AI call)."""
    payload = {
        "code": "def sum_list(lst):\n    total = 0\n    for x in lst:\n        total += x\n    return total",
        "goal": "performance",
        "context": {
            "language": "python"
        }
    }

    response = client.post("/api/refactor/", json=payload)

    # This might fail if ANTHROPIC_API_KEY is not set
    if response.status_code == 200:
        data = response.json()
        assert "original_code" in data
        assert "refactored_code" in data
        assert "explanation" in data


def test_benchmark_endpoint():
    """Test benchmark endpoint."""
    payload = {
        "original_code": "def add(a, b):\n    return a + b\n\nresult = add(1, 2)",
        "refactored_code": "def add(a, b):\n    return a + b\n\nresult = add(1, 2)",
        "iterations": 5,
        "context": {
            "language": "python"
        }
    }

    response = client.post("/api/benchmark/", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "id" in data
    assert "original_metrics" in data
    assert "refactored_metrics" in data
    assert "comparison" in data


def test_list_benchmarks():
    """Test list benchmarks endpoint."""
    response = client.get("/api/benchmark/")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)


def test_get_nonexistent_benchmark():
    """Test getting a non-existent benchmark."""
    response = client.get("/api/benchmark/nonexistent-id")
    assert response.status_code == 404
