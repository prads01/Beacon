"""
Test Claude API integration for code refactoring.

This script tests:
1. API key configuration
2. Claude API connection
3. Code refactoring with Claude
4. End-to-end refactoring workflow
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from app.services.claude_service import ClaudeService
from app.models.schemas import CodeContext, LanguageEnum, RefactoringGoalEnum


def print_section(title: str):
    """Print formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


async def test_api_key_configuration():
    """Test 1: Verify API key is configured."""
    print_section("TEST 1: API Key Configuration")

    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        print("❌ ANTHROPIC_API_KEY not found in .env file")
        print("\nTo fix:")
        print("1. Open backend/.env")
        print("2. Set ANTHROPIC_API_KEY=your_actual_api_key")
        print("3. Get API key from: https://console.anthropic.com/settings/keys")
        return False

    if api_key == "your_anthropic_api_key_here":
        print("❌ ANTHROPIC_API_KEY is still set to placeholder value")
        print("\nTo fix:")
        print("1. Open backend/.env")
        print("2. Replace 'your_anthropic_api_key_here' with your actual API key")
        print("3. Get API key from: https://console.anthropic.com/settings/keys")
        return False

    # Mask the key for security
    masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
    print(f"✅ API key configured: {masked_key}")
    print(f"✅ Key length: {len(api_key)} characters")

    return True


async def test_claude_service_initialization():
    """Test 2: Initialize Claude service."""
    print_section("TEST 2: Claude Service Initialization")

    try:
        claude_service = ClaudeService()

        print(f"✅ Claude service initialized")
        print(f"   Model: {claude_service.model}")
        print(f"   Max tokens: {claude_service.max_tokens}")
        print(f"   Temperature: {claude_service.temperature}")

        return claude_service

    except ValueError as e:
        print(f"❌ Failed to initialize: {e}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return None


async def test_simple_refactoring():
    """Test 3: Simple code refactoring."""
    print_section("TEST 3: Simple Code Refactoring")

    claude_service = ClaudeService()

    # Simple inefficient code
    code = """
def calculate_sum(numbers):
    total = 0
    for num in numbers:
        total = total + num
    return total
"""

    print("Original code:")
    print("-" * 70)
    print(code)
    print("-" * 70)

    print("\nSending to Claude API for refactoring...")
    print("Goal: Performance optimization\n")

    try:
        result = await claude_service.refactor_code(
            code=code,
            goal=RefactoringGoalEnum.PERFORMANCE,
            context=None,
            relevant_patterns=[],
            preserve_functionality=True,
            apply_best_practices=True
        )

        print("✅ Refactoring successful!\n")

        print("Refactored code:")
        print("-" * 70)
        print(result['refactored_code'])
        print("-" * 70)

        print(f"\nChanges made:")
        for i, change in enumerate(result.get('changes_made', []), 1):
            print(f"  {i}. {change}")

        print(f"\nExplanation:")
        explanation = result.get('explanation', 'N/A')
        for line in explanation.split('\n'):
            print(f"  {line}")

        print(f"\nConfidence score: {result.get('confidence_score', 0):.2f}")

        return True

    except Exception as e:
        print(f"❌ Refactoring failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_refactoring_with_context():
    """Test 4: Refactoring with code context."""
    print_section("TEST 4: Refactoring with Context")

    claude_service = ClaudeService()

    code = """
def process_users(users):
    active_users = []
    for user in users:
        if user['status'] == 'active':
            active_users.append(user['name'])
    return active_users
"""

    context = CodeContext(
        language=LanguageEnum.PYTHON,
        file_path="services/user_processor.py",
        framework="FastAPI",
        dependencies=["pydantic", "sqlalchemy"]
    )

    print("Code with context:")
    print(f"  File: {context.file_path}")
    print(f"  Framework: {context.framework}")
    print(f"  Dependencies: {', '.join(context.dependencies)}")
    print()
    print(code)

    print("\nRefactoring for readability...\n")

    try:
        result = await claude_service.refactor_code(
            code=code,
            goal=RefactoringGoalEnum.READABILITY,
            context=context,
            preserve_functionality=True
        )

        print("✅ Refactoring successful!\n")

        print("Refactored code:")
        print("-" * 70)
        print(result['refactored_code'])
        print("-" * 70)

        print(f"\nChanges made:")
        for change in result.get('changes_made', []):
            print(f"  • {change}")

        return True

    except Exception as e:
        print(f"❌ Refactoring failed: {e}")
        return False


async def test_analysis_suggestions():
    """Test 5: Get analysis suggestions."""
    print_section("TEST 5: Analysis Suggestions")

    claude_service = ClaudeService()

    code = """
def find_max(items):
    max_val = items[0]
    for i in range(1, len(items)):
        if items[i] > max_val:
            max_val = items[i]
    return max_val
"""

    # Mock complexity and issues
    from app.models.schemas import ComplexityMetrics, Issue

    complexity = ComplexityMetrics(
        cyclomatic_complexity=3,
        cognitive_complexity=4,
        lines_of_code=6,
        maintainability_index=65.0
    )

    issues = [
        Issue(
            type="code_smell",
            severity="medium",
            message="Manual iteration could use built-in max()",
            line_number=3
        )
    ]

    print("Code to analyze:")
    print(code)
    print(f"\nComplexity: {complexity.cyclomatic_complexity}")
    print(f"Issues: {len(issues)}\n")

    try:
        suggestions = await claude_service.get_analysis_suggestions(
            code=code,
            complexity=complexity,
            issues=issues,
            context=None
        )

        print(f"✅ Received {len(suggestions)} suggestions:\n")

        for i, suggestion in enumerate(suggestions, 1):
            print(f"{i}. {suggestion}")

        return True

    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return False


async def test_refactoring_preview():
    """Test 6: Quick refactoring preview."""
    print_section("TEST 6: Refactoring Preview")

    claude_service = ClaudeService()

    code = """
def duplicate_check(items):
    duplicates = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j] and items[i] not in duplicates:
                duplicates.append(items[i])
    return duplicates
"""

    print("Code:")
    print(code)
    print("\nGenerating quick preview...\n")

    try:
        preview = await claude_service.preview_refactoring(
            code=code,
            goal=RefactoringGoalEnum.PERFORMANCE
        )

        print("✅ Preview generated:\n")

        for i, change in enumerate(preview.get('suggested_changes', []), 1):
            print(f"{i}. {change}")

        return True

    except Exception as e:
        print(f"❌ Preview failed: {e}")
        return False


async def test_complex_refactoring():
    """Test 7: Complex code refactoring."""
    print_section("TEST 7: Complex Code Refactoring")

    claude_service = ClaudeService()

    code = """
class UserManager:
    def __init__(self):
        self.users = []

    def add_user(self, name, email, age):
        user = {'name': name, 'email': email, 'age': age}
        self.users.append(user)

    def get_active_users(self):
        active = []
        for user in self.users:
            if user['age'] > 0:
                active.append(user)
        return active

    def find_user_by_email(self, email):
        for user in self.users:
            if user['email'] == email:
                return user
        return None
"""

    print("Complex code:")
    print(code)
    print("\nRefactoring for best practices...\n")

    try:
        result = await claude_service.refactor_code(
            code=code,
            goal=RefactoringGoalEnum.BEST_PRACTICES,
            preserve_functionality=True,
            apply_best_practices=True
        )

        print("✅ Complex refactoring successful!\n")

        print("Refactored code:")
        print("-" * 70)
        print(result['refactored_code'])
        print("-" * 70)

        print(f"\nKey improvements:")
        for change in result.get('changes_made', []):
            print(f"  • {change}")

        return True

    except Exception as e:
        print(f"❌ Complex refactoring failed: {e}")
        return False


async def main():
    """Run all Claude API tests."""
    print("\n" + "=" * 70)
    print("  CLAUDE API INTEGRATION TEST SUITE")
    print("  Testing code refactoring with Claude API")
    print("=" * 70)

    results = []

    # Test 1: API key configuration
    api_key_ok = await test_api_key_configuration()
    results.append(("API Key Configuration", api_key_ok))

    if not api_key_ok:
        print("\n⚠️  Please configure your API key before running other tests")
        return 1

    # Test 2: Service initialization
    service = await test_claude_service_initialization()
    results.append(("Service Initialization", service is not None))

    if service is None:
        print("\n❌ Cannot proceed without Claude service")
        return 1

    # Test 3: Simple refactoring
    test3 = await test_simple_refactoring()
    results.append(("Simple Refactoring", test3))

    # Test 4: Refactoring with context
    test4 = await test_refactoring_with_context()
    results.append(("Refactoring with Context", test4))

    # Test 5: Analysis suggestions
    test5 = await test_analysis_suggestions()
    results.append(("Analysis Suggestions", test5))

    # Test 6: Preview
    test6 = await test_refactoring_preview()
    results.append(("Refactoring Preview", test6))

    # Test 7: Complex refactoring
    test7 = await test_complex_refactoring()
    results.append(("Complex Refactoring", test7))

    # Summary
    print_section("TEST SUMMARY")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}  {test_name}")

    print(f"\nResults: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! Claude API integration is working!")
        print("\nYou can now:")
        print("  • Use /api/refactor/ endpoint for code refactoring")
        print("  • Code will be automatically refactored using Claude")
        print("  • Functions will be chunked and indexed")
        print("  • Similar patterns will be retrieved from RAG")
        return 0
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
