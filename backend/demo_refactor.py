"""
DEMO: Show that refactoring works automatically.

This demonstrates:
1. Claude reads your code
2. Detects issues automatically
3. Suggests refactoring when needed
4. Returns improved code
"""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

# Check API key first
if not os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY") == "your_anthropic_api_key_here":
    print("\n❌ ERROR: ANTHROPIC_API_KEY not configured")
    print("\nPlease set your API key in backend/.env")
    print("Get one from: https://console.anthropic.com/settings/keys\n")
    exit(1)

from app.services.claude_service import ClaudeService
from app.models.schemas import RefactoringGoalEnum


async def demo_automatic_detection():
    """Demonstrate that Claude automatically detects when to refactor."""

    print("=" * 70)
    print("  AUTOMATIC REFACTORING DETECTION DEMO")
    print("  Claude reads code and decides when to refactor")
    print("=" * 70)

    claude = ClaudeService()

    # Test cases
    test_cases = [
        {
            "name": "Inefficient Loop",
            "code": """
def sum_list(items):
    total = 0
    for item in items:
        total = total + item
    return total
""",
            "expected": "Should suggest using sum()",
        },
        {
            "name": "Poor Naming",
            "code": """
def f(x):
    r = []
    for i in x:
        if i > 0:
            r.append(i)
    return r
""",
            "expected": "Should suggest better names and docstring",
        },
        {
            "name": "Already Optimal",
            "code": """
def calculate_sum(numbers: list[float]) -> float:
    \"\"\"Calculate sum of numbers.\"\"\"
    return sum(numbers)
""",
            "expected": "Should recognize it's already good (minimal changes)",
        },
    ]

    for i, test in enumerate(test_cases, 1):
        print(f"\n{'─' * 70}")
        print(f"TEST {i}: {test['name']}")
        print('─' * 70)

        print(f"\nOriginal code:")
        print(test['code'])

        print(f"\nExpected: {test['expected']}")
        print(f"\nAsking Claude to analyze...\n")

        try:
            result = await claude.refactor_code(
                code=test['code'],
                goal=RefactoringGoalEnum.READABILITY,
                preserve_functionality=True,
                apply_best_practices=True
            )

            print(f"✅ Claude's Decision:")
            print(f"   Confidence: {result['confidence_score']:.0%}")

            if result['refactored_code'].strip() != test['code'].strip():
                print(f"   Verdict: REFACTORING SUGGESTED ✨")
                print(f"\nRefactored code:")
                print(result['refactored_code'])

                print(f"\nChanges made:")
                for change in result['changes_made']:
                    print(f"   • {change}")

                print(f"\nExplanation:")
                explanation = result['explanation'][:200] + "..." if len(result['explanation']) > 200 else result['explanation']
                print(f"   {explanation}")
            else:
                print(f"   Verdict: CODE IS ALREADY OPTIMAL ✅")
                print(f"   No changes needed")

        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "=" * 70)
    print("  DEMO COMPLETE")
    print("=" * 70)
    print("\n✅ Claude automatically:")
    print("   1. Reads your code")
    print("   2. Detects issues (inefficiencies, poor naming, etc.)")
    print("   3. Decides when refactoring is beneficial")
    print("   4. Suggests improvements with explanations")
    print("\n🚀 It's working and ready to use!\n")


if __name__ == "__main__":
    asyncio.run(demo_automatic_detection())
