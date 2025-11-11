"""
Simple API testing script for Beacon backend.

Run this script to test the main API endpoints after starting the server.
"""

import requests
import json
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"


def print_response(response: requests.Response, title: str):
    """Print formatted API response."""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    print(f"\nResponse:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
    print(f"{'='*60}\n")


def test_health():
    """Test health check endpoint."""
    print("\n🏥 Testing Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    print_response(response, "Health Check")
    return response.status_code == 200


def test_analyze():
    """Test code analysis endpoint."""
    print("\n🔍 Testing Code Analysis...")

    sample_code = """
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n-1)
"""

    payload = {
        "code": sample_code,
        "context": {
            "language": "python"
        },
        "include_suggestions": True
    }

    response = requests.post(
        f"{BASE_URL}/api/analyze/",
        json=payload
    )
    print_response(response, "Code Analysis")
    return response.status_code == 200


def test_quick_analyze():
    """Test quick analysis endpoint."""
    print("\n⚡ Testing Quick Analysis...")

    sample_code = "def add(a, b): return a + b"

    response = requests.post(
        f"{BASE_URL}/api/analyze/quick?code={sample_code}&language=python"
    )
    print_response(response, "Quick Analysis")
    return response.status_code == 200


def test_refactor():
    """Test code refactoring endpoint."""
    print("\n🔧 Testing Code Refactoring...")

    sample_code = """
def sum_list(lst):
    total = 0
    for x in lst:
        total += x
    return total
"""

    payload = {
        "code": sample_code,
        "goal": "performance",
        "context": {
            "language": "python"
        },
        "preserve_functionality": True,
        "apply_best_practices": True
    }

    response = requests.post(
        f"{BASE_URL}/api/refactor/",
        json=payload
    )
    print_response(response, "Code Refactoring")
    return response.status_code == 200


def test_benchmark():
    """Test benchmarking endpoint."""
    print("\n📊 Testing Benchmark...")

    original_code = """
def sum_list(lst):
    total = 0
    for x in lst:
        total += x
    return total

# Test execution
result = sum_list([1, 2, 3, 4, 5])
"""

    refactored_code = """
def sum_list(lst):
    return sum(lst)

# Test execution
result = sum_list([1, 2, 3, 4, 5])
"""

    payload = {
        "original_code": original_code,
        "refactored_code": refactored_code,
        "iterations": 10,
        "context": {
            "language": "python"
        }
    }

    response = requests.post(
        f"{BASE_URL}/api/benchmark/",
        json=payload
    )
    print_response(response, "Benchmark")

    # If successful, test GET endpoint
    if response.status_code == 200:
        benchmark_id = response.json().get("id")
        if benchmark_id:
            print("\n📋 Testing Get Benchmark...")
            get_response = requests.get(
                f"{BASE_URL}/api/benchmark/{benchmark_id}"
            )
            print_response(get_response, "Get Benchmark")

    return response.status_code == 200


def test_list_benchmarks():
    """Test list benchmarks endpoint."""
    print("\n📝 Testing List Benchmarks...")

    response = requests.get(
        f"{BASE_URL}/api/benchmark/?limit=5"
    )
    print_response(response, "List Benchmarks")
    return response.status_code == 200


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("🚀 Beacon API Testing Suite")
    print("="*60)

    try:
        # Check if server is running
        print("\n🔌 Checking if server is running...")
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Server is running at {BASE_URL}")
        print(f"Response: {response.json()}")
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: Cannot connect to server at {BASE_URL}")
        print("Please make sure the server is running (python main.py)")
        return

    # Run tests
    results = {
        "Health Check": test_health(),
        "Code Analysis": test_analyze(),
        "Quick Analysis": test_quick_analyze(),
        "Code Refactoring": test_refactor(),
        "Benchmark": test_benchmark(),
        "List Benchmarks": test_list_benchmarks()
    }

    # Print summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)

    passed = sum(1 for result in results.values() if result)
    total = len(results)

    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20} {status}")

    print(f"\n{'='*60}")
    print(f"Total: {passed}/{total} tests passed")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
