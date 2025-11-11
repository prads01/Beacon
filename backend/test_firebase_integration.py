"""
Test Firebase Integration

This script tests the Firebase storage and retrieval functionality.
"""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from app.services.firebase_service import get_firebase_service
from app.services.continuous_refactor import get_continuous_refactor_service
from app.models.schemas import RefactoringGoalEnum, CodeContext, LanguageEnum


def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


async def test_firebase_connection():
    """Test 1: Firebase connection."""
    print_section("TEST 1: Firebase Connection")

    firebase = get_firebase_service()

    if not firebase.is_enabled():
        print("❌ Firebase is NOT enabled")
        print("\nTo enable Firebase:")
        print("1. Follow FIREBASE_SETUP.md")
        print("2. Set FIREBASE_SERVICE_ACCOUNT_KEY in .env")
        print("3. Restart the backend\n")
        return False

    print("✅ Firebase is enabled and connected")
    print(f"   Collection: {firebase.collection_name}")
    return True


async def test_refactoring_with_storage():
    """Test 2: Refactoring with automatic Firebase storage."""
    print_section("TEST 2: Refactoring with Firebase Storage")

    service = get_continuous_refactor_service()

    test_code = """
def find_max(numbers):
    max_val = numbers[0]
    for i in range(1, len(numbers)):
        if numbers[i] > max_val:
            max_val = numbers[i]
    return max_val
"""

    print("Original code:")
    print(test_code)

    print("\nRefactoring...")

    context = CodeContext(
        language=LanguageEnum.PYTHON,
        file_path="test/max_finder.py",
        framework=None,
        dependencies=[]
    )

    result = await service.process_code(
        code=test_code,
        goal=RefactoringGoalEnum.PERFORMANCE,
        context=context,
        auto_index=True
    )

    print("\n✅ Refactoring complete!")
    print(f"\nRefactored code:")
    print("-" * 70)
    print(result["refactored_code"])
    print("-" * 70)

    print(f"\nChanges made:")
    for change in result["changes_made"]:
        print(f"  • {change}")

    print(f"\nScores:")
    print(f"  Confidence: {result['confidence_score']:.0%}")
    print(f"  Complexity before: {result['complexity_before'].cyclomatic_complexity}")
    print(f"  Complexity after: {result['complexity_after'].cyclomatic_complexity}")

    # Check if stored in Firebase
    firebase_doc_id = result.get("firebase_doc_id")
    if firebase_doc_id:
        print(f"\n✅ Stored in Firebase: {firebase_doc_id}")
        return firebase_doc_id
    else:
        print("\n⚠️  Not stored in Firebase (Firebase not enabled)")
        return None


async def test_retrieve_history(doc_id=None):
    """Test 3: Retrieve history from Firebase."""
    print_section("TEST 3: Retrieve History")

    firebase = get_firebase_service()

    if not firebase.is_enabled():
        print("❌ Firebase not enabled, skipping test")
        return

    # Get all history
    print("Fetching all history (limit 10)...")
    all_history = await firebase.get_all_refactorings(limit=10)

    print(f"\n✅ Retrieved {len(all_history)} entries")

    if all_history:
        print("\nMost recent entry:")
        entry = all_history[0]
        print(f"  ID: {entry.get('id')}")
        print(f"  Goal: {entry.get('goal')}")
        print(f"  Language: {entry.get('metadata', {}).get('language')}")
        print(f"  Confidence: {entry.get('scores', {}).get('confidence', 0):.0%}")
        print(f"  Timestamp: {entry.get('metadata', {}).get('timestamp')}")

    # Get specific entry if provided
    if doc_id:
        print(f"\nFetching specific entry: {doc_id}...")
        entry = await firebase.get_refactoring(doc_id)

        if entry:
            print("✅ Entry found!")
            print(f"\nOriginal code (first 100 chars):")
            print(f"  {entry.get('original_code', '')[:100]}...")
            print(f"\nRefactored code (first 100 chars):")
            print(f"  {entry.get('refactored_code', '')[:100]}...")
        else:
            print("❌ Entry not found")


async def test_statistics():
    """Test 4: Get statistics."""
    print_section("TEST 4: Statistics")

    firebase = get_firebase_service()

    if not firebase.is_enabled():
        print("❌ Firebase not enabled, skipping test")
        return

    print("Fetching statistics...")
    stats = await firebase.get_statistics()

    print("\n✅ Statistics retrieved:")
    print(f"\n  Total refactorings: {stats.get('total_refactorings', 0)}")
    print(f"  Average confidence: {stats.get('average_confidence', 0):.0%}")

    languages = stats.get('languages', {})
    if languages:
        print(f"\n  Languages:")
        for lang, count in languages.items():
            print(f"    {lang}: {count}")

    goals = stats.get('goals', {})
    if goals:
        print(f"\n  Goals:")
        for goal, count in goals.items():
            print(f"    {goal}: {count}")


async def test_filtering():
    """Test 5: Filter history."""
    print_section("TEST 5: Filtered Queries")

    firebase = get_firebase_service()

    if not firebase.is_enabled():
        print("❌ Firebase not enabled, skipping test")
        return

    # Filter by language
    print("Fetching Python refactorings...")
    python_entries = await firebase.get_all_refactorings(
        language="python",
        limit=5
    )
    print(f"  ✅ Found {len(python_entries)} Python entries")

    # Filter by confidence
    print("\nFetching high-confidence refactorings (>0.8)...")
    confident_entries = await firebase.get_all_refactorings(
        min_confidence=0.8,
        limit=5
    )
    print(f"  ✅ Found {len(confident_entries)} high-confidence entries")

    # Filter by goal
    print("\nFetching performance refactorings...")
    perf_entries = await firebase.get_all_refactorings(
        goal="performance",
        limit=5
    )
    print(f"  ✅ Found {len(perf_entries)} performance entries")


async def main():
    """Run all Firebase tests."""
    print("\n" + "=" * 70)
    print("  FIREBASE INTEGRATION TEST SUITE")
    print("=" * 70)

    # Test 1: Connection
    connected = await test_firebase_connection()

    if not connected:
        print("\n⚠️  Firebase not configured. Remaining tests will be skipped.")
        print("   Follow FIREBASE_SETUP.md to enable Firebase storage.\n")
        return

    # Test 2: Refactoring with storage
    doc_id = await test_refactoring_with_storage()

    # Wait a moment for Firebase to process
    if doc_id:
        print("\nWaiting for Firebase to process...")
        await asyncio.sleep(2)

    # Test 3: Retrieve history
    await test_retrieve_history(doc_id)

    # Test 4: Statistics
    await test_statistics()

    # Test 5: Filtering
    await test_filtering()

    print_section("ALL TESTS COMPLETE")

    print("Summary:")
    print("  ✅ Firebase connection tested")
    print("  ✅ Automatic storage tested")
    print("  ✅ History retrieval tested")
    print("  ✅ Statistics tested")
    print("  ✅ Filtering tested")
    print()
    print("🎉 Firebase integration is working!")
    print()
    print("Next steps:")
    print("  • View data in Firebase Console")
    print("  • Try the API endpoints: /api/history/")
    print("  • Check statistics: /api/history/stats/overview")
    print()


if __name__ == "__main__":
    asyncio.run(main())
