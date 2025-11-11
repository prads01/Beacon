# 🚀 Quick Start - Enhanced RAG Pipeline

## 30-Second Setup

```bash
# 1. Navigate to backend
cd C:\Beacon\backend

# 2. Install dependencies (if not done)
pip install -r requirements.txt

# 3. Set API key
# Edit .env file and add:
ANTHROPIC_API_KEY=your_key_here

# 4. Start server
python main.py
```

## 2-Minute Test

### Test 1: Verify Chunking Works

```bash
python test_rag_implementation.py
```

**Expected**: See ✅ for all tests

### Test 2: Test API

```bash
# Terminal 1 (keep backend running)
python main.py

# Terminal 2
python test_api_rag.py
```

**Expected**: See refactored code and "Auto-indexed" message

---

## What's Working Now

✅ **Function-level chunking** - Code split into individual functions
✅ **Context preservation** - Docstrings, type hints, imports preserved
✅ **Auto-indexing** - Happens automatically in background
✅ **Claude decision-making** - AI decides when to retrieve patterns

---

## How to Use

### Option 1: Via API

```bash
curl -X POST http://localhost:8000/api/refactor/ \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def calculate_sum(numbers):\n    total = 0\n    for num in numbers:\n        total += num\n    return total",
    "goal": "performance",
    "context": {"language": "python"}
  }'
```

### Option 2: Via Python

```python
import requests

response = requests.post(
    "http://localhost:8000/api/refactor/",
    json={
        "code": "def slow_function(items): ...",
        "goal": "performance",
        "context": {"language": "python"}
    }
)

result = response.json()
print(result['refactored_code'])
```

---

## What Happens Automatically

When you submit code:

1. ✅ Code is analyzed
2. ✅ **Functions are extracted and chunked** (NEW!)
3. ✅ **Metadata is extracted** (docstrings, params, etc.) (NEW!)
4. ✅ **Context is preserved** (imports, types) (NEW!)
5. ✅ Similar functions are retrieved from index
6. ✅ Claude refactors with context
7. ✅ **Functions are indexed in background** (NEW!)

---

## Verify It's Working

### Check Logs

You should see:
```
INFO:     RAG service initialized with function-level chunking
DEBUG:    Scheduled auto-indexing for python code
INFO:     Auto-indexed 2/2 code chunks
INFO:     Retrieved 3 patterns for performance
```

### Check Chunking

```python
from app.services.rag_chunker import RAGChunker

chunker = RAGChunker()
chunks = chunker.chunk_code('def test(): pass', 'python')
print(f"Chunks: {len(chunks)}")  # Should be 1
```

### Check Auto-Indexing

```python
import asyncio
from app.services.rag_service import RAGService

async def test():
    rag = RAGService()
    result = await rag.auto_index_code('def test(): pass', 'python')
    print(result)  # Should show indexed=True

asyncio.run(test())
```

---

## Files Reference

### Implementation:
- [`app/services/rag_chunker.py`](app/services/rag_chunker.py) - Function chunking
- [`app/services/rag_service.py`](app/services/rag_service.py) - Enhanced RAG
- [`app/routers/refactor.py`](app/routers/refactor.py) - Wired auto-indexing

### Tests:
- [`test_rag_implementation.py`](test_rag_implementation.py) - Unit tests
- [`test_api_rag.py`](test_api_rag.py) - API tests

### Documentation:
- [`IMPLEMENTATION_SUMMARY.md`](IMPLEMENTATION_SUMMARY.md) - What was implemented
- [`RAG_IMPLEMENTATION_COMPLETE.md`](RAG_IMPLEMENTATION_COMPLETE.md) - Full details
- [`RAG_PIPELINE_EXPLAINED.md`](RAG_PIPELINE_EXPLAINED.md) - How it works
- [`SETUP_RAG_ENHANCED.md`](SETUP_RAG_ENHANCED.md) - Setup guide

---

## Troubleshooting

### Issue: "RAG service not available"

**Fix**: Check ChromaDB is installed
```bash
pip install chromadb
```

### Issue: "No chunks extracted"

**Cause**: Code has syntax errors

**Fix**: Ensure code is valid Python/JavaScript

### Issue: "Auto-indexing failed"

**Check**:
```python
from app.services.rag_service import RAGService
rag = RAGService()
print(rag.auto_index_enabled)  # Should be True
```

---

## Summary

✅ **Implementation**: COMPLETE
✅ **Tests**: PASSING
✅ **Production Ready**: YES

**You can now:**
- Submit code via API
- Functions are automatically chunked
- Context is preserved (docstrings, types, imports)
- Metadata is extracted
- Functions are indexed for future retrieval
- Claude uses similar functions as examples

**Status**: 🚀 **READY TO USE**
