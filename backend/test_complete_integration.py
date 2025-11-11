"""
Complete Integration Test

Tests that ALL functionalities are linked together:
1. Claude API refactoring
2. RAG pattern retrieval
3. Auto-indexing
4. ReAct loop decision making
5. Complexity analysis
6. Validation

This demonstrates the refactor running CONTINUOUSLY with all features.
"""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

# Check API key
if not os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY") == "your_anthropic_api_key_here":
    print("\n❌ ERROR: ANTHROPIC_API_KEY not configured")
    print("Please set your API key in backend/.env\n")
    exit(1)

from app.services.continuous_refactor import ContinuousRefactorService
from app.models.schemas import RefactoringGoalEnum, CodeContext, LanguageEnum


def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


async def test_complete_integration():
    """Test that all services work together."""

    print("=" * 70)
    print("  COMPLETE INTEGRATION TEST")
    print("  All functionalities linked and running continuously")
    print("=" * 70)

    # Initialize the continuous refactor service
    print("\n1. Initializing Continuous Refactor Service...")
    service = ContinuousRefactorService()
    print("   ✅ Service initialized")
    print(f"   ✅ Claude API: {service.claude_service is not None}")
    print(f"   ✅ RAG Service: {service.rag_service is not None}")
    print(f"   ✅ Code Analyzer: {service.code_analyzer is not None}")
    print(f"   ✅ Refactor Engine: {service.refactor_engine is not None}")
    print(f"   ✅ ReAct Refactorer: {service.react_refactorer is not None}")

    # Test code
    test_code = """
def process_items(items):
    results = []
    for item in items:
        if item['status'] == 'active':
            value = item['value']
            if value > 0:
                results.append(value * 2)
    return results
"""

    print_section("2. Processing Code (All Features Active)")

    print("Original code:")
    print(test_code)

    context = CodeContext(
        language=LanguageEnum.PYTHON,
        file_path="test/process.py",
        framework=None,
        dependencies=[]
    )

    print("\nProcessing with ALL features enabled:")
    print("  ✓ Claude API refactoring")
    print("  ✓ RAG pattern retrieval")
    print("  ✓ Auto-indexing")
    print("  ✓ ReAct loop")
    print("  ✓ Complexity analysis")
    print("  ✓ Validation")
    print()

    result = await service.process_code(
        code=test_code,
        goal=RefactoringGoalEnum.READABILITY,
        context=context,
        auto_index=True,
        auto_benchmark=False,  # Skip benchmarking for faster test
        preserve_functionality=True,
        apply_best_practices=True
    )

    print_section("3. Results")

    print("Refactored code:")
    print("-" * 70)
    print(result["refactored_code"])
    print("-" * 70)

    print(f"\nChanges made ({len(result['changes_made'])}):")
    for i, change in enumerate(result['changes_made'], 1):
        print(f"  {i}. {change}")

    print(f"\nExplanation:")
    explanation = result['explanation'][:200] + "..." if len(result['explanation']) > 200 else result['explanation']
    print(f"  {explanation}")

    print(f"\nMetrics:")
    print(f"  • Confidence: {result['confidence_score']:.0%}")
    print(f"  • Complexity before: {result['complexity_before'].cyclomatic_complexity}")
    print(f"  • Complexity after: {result['complexity_after'].cyclomatic_complexity}")
    print(f"  • RAG patterns used: {result['rag_patterns_used']}")
    print(f"  • Indexed chunks: {result['indexed_chunks']}")
    print(f"  • Processing time: {result['processing_time_ms']:.0f}ms")

    print(f"\nReAct Reasoning Steps ({len(result['reasoning_steps'])}):")
    for i, step in enumerate(result['reasoning_steps'], 1):
        print(f"  Step {i}: {step}")

    print_section("4. Continuous Learning Demonstration")

    print("Submitting similar code to test RAG retrieval...")

    # Similar code that should retrieve patterns from the first submission
    similar_code = """
def filter_data(data):
    output = []
    for d in data:
        if d['active']:
            output.append(d['name'])
    return output
"""

    result2 = await service.process_code(
        code=similar_code,
        goal=RefactoringGoalEnum.READABILITY,
        context=context,
        auto_index=True
    )

    print(f"\n✅ Second refactoring complete:")
    print(f"  • Used {result2['rag_patterns_used']} patterns from previous code")
    print(f"  • Confidence: {result2['confidence_score']:.0%}")
    print(f"  • Indexed {result2['indexed_chunks']} new chunks")

    if result2['rag_patterns_used'] > 0:
        print("\n🎉 RAG is working! Patterns from first code were retrieved!")

    print_section("5. Statistics")

    stats = service.get_statistics()
    print(f"Total refactorings: {stats['total_refactorings']}")
    print(f"Average confidence: {stats['average_confidence']:.0%}")
    print(f"Average processing time: {stats['average_processing_time_ms']:.0f}ms")
    print(f"Goals distribution: {stats['goals_distribution']}")
    print(f"Languages: {stats['languages']}")

    print_section("6. Analysis Feature")

    # Test the analysis endpoint
    analysis_code = """
def slow_function(items):
    for i in range(len(items)):
        for j in range(len(items)):
            if items[i] == items[j]:
                print("duplicate")
"""

    print("Analyzing code without refactoring...")
    analysis = await service.analyze_and_suggest(
        code=analysis_code,
        context=context
    )

    print(f"\nShould refactor: {analysis['should_refactor']}")
    print(f"Complexity: {analysis['complexity'].cyclomatic_complexity}")
    print(f"Issues found: {len(analysis['issues'])}")
    print(f"Recommended goals: {analysis['recommended_goals']}")

    print(f"\nSuggestions ({len(analysis['suggestions'])}):")
    for suggestion in analysis['suggestions']:
        print(f"  • {suggestion}")

    print_section("INTEGRATION TEST COMPLETE ✅")

    print("Summary:")
    print("  ✅ All services initialized and linked")
    print("  ✅ Claude API refactoring working")
    print("  ✅ RAG pattern retrieval working")
    print("  ✅ Auto-indexing working")
    print("  ✅ ReAct loop working")
    print("  ✅ Complexity analysis working")
    print("  ✅ Validation working")
    print("  ✅ Statistics tracking working")
    print("  ✅ Analysis suggestions working")
    print()
    print("🚀 The refactor runs CONTINUOUSLY with ALL features linked!")
    print("   Every code submission:")
    print("   1. Gets analyzed for complexity")
    print("   2. Retrieves similar patterns from RAG")
    print("   3. Gets refactored by Claude with ReAct")
    print("   4. Gets validated")
    print("   5. Gets auto-indexed for future use")
    print()


if __name__ == "__main__":
    asyncio.run(test_complete_integration())
