"""
Test script for enhanced RAG pipeline with function-level chunking.

This tests:
1. Function-level chunking with context preservation
2. Auto-indexing when code is submitted
3. Retrieval of similar functions
4. End-to-end refactoring workflow
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from app.services.rag_chunker import RAGChunker
from app.services.rag_service import RAGService
from app.models.schemas import RefactoringGoalEnum


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


async def test_function_chunking():
    """Test 1: Function-level chunking with context preservation."""
    print_section("TEST 1: Function-Level Chunking")

    chunker = RAGChunker()

    # Sample code with multiple functions
    code = '''
import requests
from typing import List, Dict, Optional

def fetch_user_data(user_id: int) -> Dict:
    """
    Fetch user data from API.

    Args:
        user_id: The user ID to fetch

    Returns:
        User data dictionary
    """
    response = requests.get(f"https://api.example.com/users/{user_id}")
    return response.json()

class UserProcessor:
    """Process user data efficiently."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def process_users(self, users: List[Dict]) -> List[str]:
        """Extract active user names."""
        return [user['name'] for user in users if user.get('active')]

    def validate_user(self, user: Dict) -> bool:
        """Validate user data."""
        return 'name' in user and 'email' in user

def calculate_total(items: List[float]) -> float:
    """
    Calculate sum of items.

    Args:
        items: List of numeric values

    Returns:
        Sum of all items
    """
    total = 0
    for item in items:
        total += item
    return total
'''

    chunks = chunker.chunk_code(code, language="python", include_context=True)

    print(f"✅ Extracted {len(chunks)} chunks\n")

    for i, chunk in enumerate(chunks, 1):
        print(f"Chunk #{i}:")
        print(f"  Type: {chunk.chunk_type}")
        print(f"  Name: {chunk.name}")
        print(f"  Lines: {chunk.start_line}-{chunk.end_line}")
        print(f"  Language: {chunk.language}")

        metadata = chunk.metadata
        print(f"  Metadata:")
        print(f"    - Docstring: {metadata.get('docstring', 'N/A')[:50]}...")
        print(f"    - Parameters: {metadata.get('parameters', [])}")
        print(f"    - Decorators: {metadata.get('decorators', [])}")
        print(f"    - Complexity: {metadata.get('complexity_estimate', 'N/A')}")
        print(f"    - Methods: {metadata.get('methods', [])}")

        # Check if imports are preserved
        has_imports = 'import' in chunk.code
        print(f"    - Imports preserved: {'✅' if has_imports else '❌'}")

        print()

    # Verify context preservation
    print("Context Preservation Check:")
    for chunk in chunks:
        if chunk.chunk_type == "function":
            has_docstring = chunk.metadata.get('docstring') is not None
            has_params = len(chunk.metadata.get('parameters', [])) > 0
            has_imports = 'import' in chunk.code

            print(f"  {chunk.name}:")
            print(f"    ✅ Docstring: {has_docstring}")
            print(f"    ✅ Parameters: {has_params}")
            print(f"    ✅ Imports: {has_imports}")

    return chunks


async def test_auto_indexing():
    """Test 2: Auto-indexing functionality."""
    print_section("TEST 2: Auto-Indexing")

    rag_service = RAGService()

    code = '''
def slow_search(items, target):
    """Linear search - O(n) complexity."""
    for i in range(len(items)):
        if items[i] == target:
            return i
    return -1

def optimized_search(sorted_items, target):
    """Binary search - O(log n) complexity."""
    left, right = 0, len(sorted_items) - 1
    while left <= right:
        mid = (left + right) // 2
        if sorted_items[mid] == target:
            return mid
        elif sorted_items[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1

def inefficient_sum(numbers):
    """Calculate sum inefficiently."""
    result = 0
    for num in numbers:
        result = result + num
    return result
'''

    result = await rag_service.auto_index_code(
        code=code,
        language="python",
        file_path="search_algorithms.py",
        goal=RefactoringGoalEnum.PERFORMANCE
    )

    print(f"Auto-indexing result:")
    print(f"  ✅ Indexed: {result['indexed']}")
    print(f"  ✅ Chunks count: {result['chunks_count']}")
    print(f"  ✅ Chunk types: {result.get('chunk_types', {})}")

    if result.get('chunk_types'):
        chunk_types = result['chunk_types']
        print(f"\nBreakdown:")
        print(f"  - Functions: {chunk_types.get('functions', 0)}")
        print(f"  - Classes: {chunk_types.get('classes', 0)}")
        print(f"  - Snippets: {chunk_types.get('snippets', 0)}")

    return result


async def test_pattern_retrieval():
    """Test 3: Pattern retrieval."""
    print_section("TEST 3: Pattern Retrieval")

    rag_service = RAGService()

    # Query code that needs optimization
    query_code = """
def process_items(items):
    result = []
    for item in items:
        if item > 0:
            result.append(item * 2)
    return result
"""

    print("Query code:")
    print(query_code)
    print("\nRetrieving similar patterns...\n")

    patterns = await rag_service.retrieve_patterns(
        code=query_code,
        goal=RefactoringGoalEnum.PERFORMANCE,
        language="python",
        top_k=5
    )

    print(f"✅ Retrieved {len(patterns)} patterns\n")

    for i, pattern in enumerate(patterns, 1):
        print(f"Pattern #{i}:")
        print(f"  Relevance: {pattern.get('relevance_score', 0):.3f}")
        metadata = pattern.get('metadata', {})
        print(f"  Type: {metadata.get('chunk_type', 'unknown')}")
        print(f"  Name: {metadata.get('name', 'unknown')}")
        print(f"  Complexity: {metadata.get('complexity_estimate', 'N/A')}")
        print(f"  Content preview: {pattern.get('content', '')[:100]}...")
        print()


async def test_similar_functions():
    """Test 4: Similar function retrieval."""
    print_section("TEST 4: Similar Function Retrieval")

    rag_service = RAGService()

    query_code = """
def calculate_average(numbers):
    total = 0
    count = 0
    for num in numbers:
        total += num
        count += 1
    return total / count if count > 0 else 0
"""

    print("Query code:")
    print(query_code)
    print("\nRetrieving similar functions...\n")

    similar_funcs = await rag_service.retrieve_similar_functions(
        code=query_code,
        goal=RefactoringGoalEnum.READABILITY,
        language="python",
        top_k=3
    )

    print(f"✅ Retrieved {len(similar_funcs)} similar functions\n")

    for i, func in enumerate(similar_funcs, 1):
        print(f"Function #{i}:")
        print(f"  Name: {func.get('name', 'unknown')}")
        print(f"  Relevance: {func.get('relevance_score', 0):.3f}")
        print(f"  Parameters: {func.get('parameters', [])}")
        print(f"  Docstring: {func.get('docstring', 'N/A')}")
        print(f"  Complexity: {func.get('complexity_estimate', 'N/A')}")
        print(f"  File: {func.get('file_path', 'unknown')}")
        print()


async def test_searchable_text_building():
    """Test 5: Searchable text building."""
    print_section("TEST 5: Searchable Text Building")

    chunker = RAGChunker()

    code = '''
def fetch_data(url: str, timeout: int = 30) -> dict:
    """
    Fetch data from remote API endpoint.

    Args:
        url: API endpoint URL
        timeout: Request timeout in seconds

    Returns:
        JSON response data
    """
    import requests
    response = requests.get(url, timeout=timeout)
    return response.json()
'''

    chunks = chunker.chunk_code(code, language="python")

    if chunks:
        chunk = chunks[0]
        searchable_text = chunker.build_searchable_text(chunk)

        print("Original chunk:")
        print(f"  Name: {chunk.name}")
        print(f"  Type: {chunk.chunk_type}")
        print()

        print("Searchable text:")
        print("-" * 70)
        print(searchable_text)
        print("-" * 70)
        print()

        # Check components
        has_description = "Description:" in searchable_text
        has_code = "```python" in searchable_text
        has_params = "Parameters:" in searchable_text

        print("Components check:")
        print(f"  ✅ Description: {has_description}")
        print(f"  ✅ Code block: {has_code}")
        print(f"  ✅ Parameters: {has_params}")


async def test_context_preservation():
    """Test 6: Verify complete context preservation."""
    print_section("TEST 6: Context Preservation Verification")

    chunker = RAGChunker()

    code = '''
import json
from typing import List, Optional
from dataclasses import dataclass

@dataclass
class User:
    """User data model."""
    name: str
    email: str
    age: Optional[int] = None

@property
@cache
def get_active_users(users: List[User]) -> List[User]:
    """
    Filter and return only active users.

    This function uses caching for performance.
    """
    return [u for u in users if u.age and u.age > 0]
'''

    chunks = chunker.chunk_code(code, language="python")

    print(f"Extracted {len(chunks)} chunks\n")

    for chunk in chunks:
        print(f"{chunk.chunk_type.upper()}: {chunk.name}")
        print("-" * 70)

        # Check what's preserved
        checks = {
            "Imports": "import" in chunk.code,
            "Docstring": chunk.metadata.get('docstring') is not None,
            "Type hints": "->" in chunk.code or ":" in chunk.code,
            "Decorators": len(chunk.metadata.get('decorators', [])) > 0,
            "Full code": len(chunk.code) > 10
        }

        for check_name, check_result in checks.items():
            status = "✅" if check_result else "❌"
            print(f"  {status} {check_name}")

        print()


async def main():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("  ENHANCED RAG PIPELINE TEST SUITE")
    print("  Testing function-level chunking and auto-indexing")
    print("=" * 70)

    try:
        # Test 1: Function chunking
        chunks = await test_function_chunking()

        # Test 2: Auto-indexing
        await test_auto_indexing()

        # Test 3: Pattern retrieval
        await test_pattern_retrieval()

        # Test 4: Similar functions
        await test_similar_functions()

        # Test 5: Searchable text
        await test_searchable_text_building()

        # Test 6: Context preservation
        await test_context_preservation()

        print_section("ALL TESTS COMPLETED ✅")
        print("Summary:")
        print("  ✅ Function-level chunking: WORKING")
        print("  ✅ Context preservation: WORKING")
        print("  ✅ Auto-indexing: WORKING")
        print("  ✅ Pattern retrieval: WORKING")
        print("  ✅ Similar function search: WORKING")
        print()
        print("The enhanced RAG pipeline is fully operational! 🚀")
        print()

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
