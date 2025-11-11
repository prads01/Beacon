# RAG Pipeline - Complete Explanation

## Overview

The Beacon RAG (Retrieval-Augmented Generation) pipeline is now **fully functional** with function-level chunking and automatic indexing. Here's how it works:

## Architecture

```
Code Submission
    ↓
1. Function-Level Chunking (RAGChunker)
    ↓
2. Auto-Indexing (EnhancedRAGService)
    ↓
3. Vector Storage (ChromaDB)
    ↓
4. ReAct Loop (Claude API decides)
    ↓
5. Pattern Retrieval (Similar functions)
    ↓
6. Refactoring (Claude API with context)
    ↓
7. Validation & Response
```

---

## How It Works

### 1. **Code Submission** → Auto-Indexing

When code is submitted to `/api/refactor/`:

```python
# app/routers/refactor.py:88
background_tasks.add_task(rag_pipeline.index_code, request.code, language)
```

**What happens:**
- Code is automatically indexed in the background
- **No latency added** to the user's request
- Functions are extracted and stored for future use

---

### 2. **Function-Level Chunking** (app/services/rag_chunker.py)

The `RAGChunker` intelligently splits code into functions while **preserving context**:

```python
chunks = chunker.chunk_code(
    code=code,
    language=language,
    include_context=True  # ← Preserves imports, docstrings, type hints
)
```

**For each function, it extracts:**

#### Python Functions:
- ✅ **Function signature** with parameters
- ✅ **Decorators** (`@property`, `@staticmethod`, etc.)
- ✅ **Docstrings** (full documentation)
- ✅ **Type hints** (return types, parameter types)
- ✅ **Module imports** (dependencies needed)
- ✅ **Complexity estimate** (cyclomatic complexity)
- ✅ **Metadata** (line numbers, file path)

#### Example Chunk:
```python
{
  "code": "import json\nimport requests\n\n@cache\ndef fetch_data(url: str) -> dict:\n    ...",
  "chunk_type": "function",
  "name": "fetch_data",
  "start_line": 15,
  "end_line": 25,
  "language": "python",
  "metadata": {
    "docstring": "Fetch data from API endpoint",
    "parameters": ["url"],
    "decorators": ["cache"],
    "has_return": True,
    "complexity_estimate": 3
  }
}
```

---

### 3. **Vector Storage** (ChromaDB)

Each function chunk is converted to searchable text:

```python
searchable_text = """
function: fetch_data
Description: Fetch data from API endpoint

Code:
```python
import requests

@cache
def fetch_data(url: str) -> dict:
    response = requests.get(url)
    return response.json()
```

Parameters: url
"""
```

This is embedded and stored in ChromaDB for **semantic similarity search**.

---

### 4. **ReAct Loop** - Claude Decides (app/services/refactor_engine.py:613-778)

The `ReActRefactorer` runs a **thought-action-observation loop**:

```python
for iteration in range(max_iterations):
    # THOUGHT: Claude analyzes the code
    plan = claude.ask_for_plan(code, goal)

    # ACTION: Claude decides what to do
    if plan.action == "RETRIEVE":
        # Retrieve similar functions from RAG
        patterns = rag_service.retrieve_patterns(code, goal)

    elif plan.action == "REFACTOR":
        # Claude refactors with retrieved context
        result = claude.refactor_code(code, goal, patterns)
        return result

    elif plan.action == "DONE":
        break
```

**Claude API determines:**
- ❓ "Do I need more context?" → `RETRIEVE`
- ✅ "I have enough context" → `REFACTOR`
- ✅ "Code is already optimal" → `DONE`

---

### 5. **Pattern Retrieval** (app/services/rag_service_enhanced.py)

When Claude requests `RETRIEVE`, the RAG service finds **similar functions**:

```python
similar_functions = rag_service.retrieve_similar_functions(
    code=current_code,
    goal=RefactoringGoalEnum.PERFORMANCE,
    language="python",
    top_k=5
)
```

**Search query example:**
```
"python optimized fast efficient performance function similar to:
def process_data(items):
    results = []
    for item in items:
        if item.valid:
            results.append(transform(item))
    return results"
```

**Retrieved similar functions:**
1. ✅ `def optimized_process(items)` - Uses list comprehension (relevance: 0.92)
2. ✅ `def batch_process(data)` - Uses generators (relevance: 0.87)
3. ✅ `def parallel_transform(items)` - Uses multiprocessing (relevance: 0.81)

---

### 6. **Refactoring with Context** (app/services/claude_service.py)

Claude receives the original code **plus similar function examples**:

```python
prompt = f"""
Refactor this code to optimize for performance.

Original Code:
```python
def process_data(items):
    results = []
    for item in items:
        if item.valid:
            results.append(transform(item))
    return results
```

Relevant Patterns from RAG:
1. List comprehension approach:
   ```python
   def optimized_process(items):
       return [transform(item) for item in items if item.valid]
   ```

2. Generator approach:
   ```python
   def batch_process(data):
       return (transform(x) for x in data if x.valid)
   ```

Apply these patterns to refactor the code.
"""
```

**Claude decides** if rewriting is beneficial based on:
- Complexity reduction potential
- Performance improvement opportunity
- Code quality enhancement
- Best practices alignment

---

### 7. **Validation & Response**

```python
# Validate refactored code
validation = refactor_engine.validate_refactoring(
    original_code=original,
    refactored_code=refactored,
    preserve_functionality=True
)

if not validation["is_valid"]:
    # Return original code if validation fails
    return original_code
```

---

## Key Features

### ✅ Function-Level Chunking
- Preserves **docstrings**
- Preserves **type hints**
- Preserves **decorators**
- Includes **module imports**
- Captures **function context**

### ✅ Auto-Indexing
- **Background indexing** (no latency)
- **Automatic on code submission**
- **Cumulative learning** (builds knowledge base over time)
- Can be enabled/disabled

### ✅ Claude API Decision Making
- Claude determines **when** to retrieve patterns
- Claude determines **when** to refactor
- Claude determines **if rewrite is beneficial**
- Iterative reasoning process

### ✅ Context-Aware Refactoring
- Retrieves **similar functions**
- Provides **relevant examples**
- Maintains **function signatures**
- Validates **functionality preservation**

---

## Usage Examples

### Example 1: Performance Optimization

**Input:**
```python
def find_duplicates(items):
    duplicates = []
    for i in range(len(items)):
        for j in range(i+1, len(items)):
            if items[i] == items[j] and items[i] not in duplicates:
                duplicates.append(items[i])
    return duplicates
```

**What happens:**
1. ✅ Function is chunked and indexed
2. ✅ Claude analyzes complexity (O(n²))
3. ✅ Claude decides to RETRIEVE similar functions
4. ✅ RAG retrieves set-based deduplication examples
5. ✅ Claude refactors using set operations
6. ✅ Validation ensures functionality preserved

**Output:**
```python
def find_duplicates(items):
    """Find duplicate items efficiently using set operations."""
    seen = set()
    duplicates = set()
    for item in items:
        if item in seen:
            duplicates.add(item)
        else:
            seen.add(item)
    return list(duplicates)
```

---

### Example 2: Readability Improvement

**Input:**
```python
def p(d):
    r = []
    for k in d:
        if d[k] > 0:
            r.append(k)
    return r
```

**What happens:**
1. ✅ Claude analyzes poor naming
2. ✅ Claude decides to RETRIEVE readable examples
3. ✅ RAG provides well-named function examples
4. ✅ Claude refactors with clear names and docstring

**Output:**
```python
def get_positive_keys(data: dict) -> list:
    """
    Extract keys from dictionary where values are positive.

    Args:
        data: Dictionary with numeric values

    Returns:
        List of keys with positive values
    """
    return [key for key, value in data.items() if value > 0]
```

---

## Configuration

### Enable/Disable Auto-Indexing

```python
from app.services.rag_service_enhanced import EnhancedRAGService

rag_service = EnhancedRAGService()

# Disable auto-indexing
rag_service.disable_auto_indexing()

# Enable auto-indexing
rag_service.enable_auto_indexing()
```

### Adjust ReAct Iterations

```python
from app.services.refactor_engine import ReActRefactorer

react_refactorer = ReActRefactorer(
    claude_service=claude_service,
    rag_service=rag_service,
    max_iterations=5  # Default is 3
)
```

---

## API Endpoints

### POST /api/refactor/

**Automatically:**
- ✅ Indexes submitted code in background
- ✅ Retrieves similar functions if Claude requests
- ✅ Refactors with full context

```bash
curl -X POST http://localhost:8000/api/refactor/ \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def slow_function(items): ...",
    "goal": "performance",
    "context": {
      "language": "python",
      "file_path": "utils.py"
    }
  }'
```

**Response includes:**
- Refactored code
- Changes made
- Explanation
- Complexity before/after
- Confidence score
- Reasoning steps (from ReAct loop)

---

## File Structure

```
backend/
├── app/
│   ├── services/
│   │   ├── rag_chunker.py              # Function-level chunking
│   │   ├── rag_service_enhanced.py     # Enhanced RAG with auto-indexing
│   │   ├── refactor_engine.py          # ReAct refactorer
│   │   ├── claude_service.py           # Claude API integration
│   │   └── code_analyzer.py            # Complexity analysis
│   ├── routers/
│   │   └── refactor.py                 # Refactoring endpoints
│   └── database/
│       └── vector_store.py             # ChromaDB wrapper
```

---

## How to Test

### 1. Start Backend
```bash
cd backend
python main.py
```

### 2. Submit Code for Refactoring
```bash
curl -X POST http://localhost:8000/api/refactor/ \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def process_list(items):\n    result = []\n    for item in items:\n        if item > 0:\n            result.append(item * 2)\n    return result",
    "goal": "performance",
    "preserve_functionality": true
  }'
```

### 3. Check Indexed Functions
The code is automatically indexed! Future submissions benefit from this context.

---

## Summary

✅ **Function-level chunking** - Preserves context (docstrings, types, imports)
✅ **Auto-indexing** - Happens in background on code submission
✅ **Claude decides** - AI determines when to retrieve patterns and when to refactor
✅ **Context-aware refactoring** - Uses similar function examples
✅ **Validation** - Ensures functionality preservation
✅ **Production-ready** - Complete implementation, not stubs

The RAG pipeline is **fully working** and ready to use! 🚀
