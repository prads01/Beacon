"""
Simple example: Refactor code using Claude API.

This demonstrates the complete workflow:
1. Load code
2. Send to Claude for refactoring
3. Get improved code back
4. Auto-index for future use
"""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from app.services.claude_service import ClaudeService
from app.services.rag_service import RAGService
from app.models.schemas import RefactoringGoalEnum


async def main():
    print("=" * 70)
    print("  CLAUDE CODE REFACTORING EXAMPLE")
    print("=" * 70)

    # Initialize services
    print("\n1. Initializing services...")
    claude = ClaudeService()
    rag = RAGService()
    print("   ✅ Claude service ready")
    print("   ✅ RAG service ready")

    # Example code to refactor
    code = """
def process_data(data):
    results = []
    for item in data:
        if item['status'] == 'active':
            value = item['value']
            if value > 0:
                processed = value * 2
                results.append(processed)
    return results
"""

    print("\n2. Original code:")
    print("-" * 70)
    print(code)
    print("-" * 70)

    # Refactor using Claude
    print("\n3. Sending to Claude API...")
    print("   Goal: Improve readability and performance")

    result = await claude.refactor_code(
        code=code,
        goal=RefactoringGoalEnum.READABILITY,
        preserve_functionality=True,
        apply_best_practices=True
    )

    print("\n4. ✅ Refactoring complete!\n")

    print("Refactored code:")
    print("-" * 70)
    print(result['refactored_code'])
    print("-" * 70)

    print("\nChanges made:")
    for i, change in enumerate(result['changes_made'], 1):
        print(f"   {i}. {change}")

    print(f"\nExplanation:")
    for line in result['explanation'].split('\n')[:3]:  # First 3 lines
        if line.strip():
            print(f"   {line}")

    print(f"\nConfidence: {result['confidence_score']:.0%}")

    # Auto-index the code
    print("\n5. Auto-indexing code for future use...")
    index_result = await rag.auto_index_code(
        code=code,
        language="python",
        file_path="examples/data_processor.py",
        goal=RefactoringGoalEnum.READABILITY
    )

    if index_result['indexed']:
        print(f"   ✅ Indexed {index_result['chunks_count']} function(s)")
        chunk_types = index_result.get('chunk_types', {})
        print(f"   Functions: {chunk_types.get('functions', 0)}")
        print(f"   Classes: {chunk_types.get('classes', 0)}")

    print("\n" + "=" * 70)
    print("  COMPLETE!")
    print("=" * 70)
    print("\n✅ Code refactored successfully")
    print("✅ Functions indexed for future retrieval")
    print("\nNext time you submit similar code, Claude will use this")
    print("as an example pattern! 🚀\n")


if __name__ == "__main__":
    # Check API key
    if not os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY") == "your_anthropic_api_key_here":
        print("\n❌ Error: ANTHROPIC_API_KEY not configured")
        print("\nPlease:")
        print("1. Open backend/.env")
        print("2. Set ANTHROPIC_API_KEY=your_actual_api_key")
        print("3. Get API key from: https://console.anthropic.com/settings/keys\n")
        exit(1)

    asyncio.run(main())
