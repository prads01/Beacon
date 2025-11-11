# 🤖 Claude API Setup Guide

## Quick Setup (2 minutes)

### Step 1: Get API Key

1. Go to [Anthropic Console](https://console.anthropic.com/settings/keys)
2. Sign up or log in
3. Click "Create Key"
4. Copy your API key

### Step 2: Configure Environment

```bash
cd C:\Beacon\backend

# Open .env file
notepad .env

# Replace this line:
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# With your actual key:
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxx
```

### Step 3: Test Connection

```bash
python test_claude_api.py
```

**Expected output:**
```
======================================================================
  TEST 1: API Key Configuration
======================================================================

✅ API key configured: sk-ant-a...xyz
✅ Key length: 108 characters

...

======================================================================
  TEST SUMMARY
======================================================================
✅ PASS  API Key Configuration
✅ PASS  Service Initialization
✅ PASS  Simple Refactoring
✅ PASS  Refactoring with Context
✅ PASS  Analysis Suggestions
✅ PASS  Refactoring Preview
✅ PASS  Complex Refactoring

Results: 7/7 tests passed

🎉 All tests passed! Claude API integration is working!
```

---

## How It Works

### Architecture

```
User Code Submission
        ↓
FastAPI Endpoint (/api/refactor/)
        ↓
ClaudeService.refactor_code()
        ↓
Claude API (Anthropic)
    ├─ Analyze code
    ├─ Generate improvements
    └─ Provide reasoning
        ↓
Response with refactored code
```

---

## API Endpoints

### 1. `/api/refactor/` - Full Refactoring

**Request:**
```bash
curl -X POST http://localhost:8000/api/refactor/ \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def sum_list(items):\n    total = 0\n    for item in items:\n        total += item\n    return total",
    "goal": "performance",
    "context": {
      "language": "python",
      "file_path": "utils.py"
    },
    "preserve_functionality": true,
    "apply_best_practices": true
  }'
```

**Response:**
```json
{
  "original_code": "def sum_list(items):\n    total = 0\n    for item in items:\n        total += item\n    return total",
  "refactored_code": "def sum_list(items: list[float]) -> float:\n    \"\"\"Calculate sum of items efficiently.\"\"\"\n    return sum(items)",
  "changes_made": [
    "Replaced manual loop with built-in sum() function",
    "Added type hints for better clarity",
    "Added docstring for documentation"
  ],
  "explanation": "The built-in sum() function is optimized in C and significantly faster than manual iteration...",
  "confidence_score": 0.95,
  "complexity_before": {
    "cyclomatic_complexity": 2,
    "lines_of_code": 5
  },
  "complexity_after": {
    "cyclomatic_complexity": 1,
    "lines_of_code": 3
  }
}
```

### 2. `/api/refactor/preview` - Quick Preview

**Request:**
```bash
curl -X POST http://localhost:8000/api/refactor/preview \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def slow_search(items, target): ...",
    "goal": "performance",
    "context": {"language": "python"}
  }'
```

**Response:**
```json
{
  "preview": {
    "suggested_changes": [
      "Use binary search instead of linear search",
      "Add type hints for clarity",
      "Document time complexity"
    ],
    "goal": "performance"
  },
  "estimated_changes": 3
}
```

---

## Refactoring Goals

### Available Goals:

| Goal | Description | Use Case |
|------|-------------|----------|
| `performance` | Optimize for speed and efficiency | Slow algorithms, loops |
| `readability` | Improve code clarity | Complex logic, poor naming |
| `maintainability` | Enhance modularity | Large functions, duplicates |
| `security` | Fix vulnerabilities | SQL injection, XSS |
| `best_practices` | Apply language standards | Pythonic patterns |

### Example: Performance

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

**Claude's refactoring:**
```python
def find_duplicates(items: list) -> list:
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

**Improvement**: O(n²) → O(n)

---

## Python API Usage

### Basic Usage

```python
import asyncio
from app.services.claude_service import ClaudeService
from app.models.schemas import RefactoringGoalEnum

async def refactor_code():
    claude = ClaudeService()

    code = """
    def calculate_average(numbers):
        total = 0
        count = 0
        for num in numbers:
            total += num
            count += 1
        return total / count if count > 0 else 0
    """

    result = await claude.refactor_code(
        code=code,
        goal=RefactoringGoalEnum.READABILITY,
        preserve_functionality=True
    )

    print("Refactored:")
    print(result['refactored_code'])

    print("\nChanges:")
    for change in result['changes_made']:
        print(f"  • {change}")

asyncio.run(refactor_code())
```

### With Context

```python
from app.models.schemas import CodeContext, LanguageEnum

context = CodeContext(
    language=LanguageEnum.PYTHON,
    file_path="services/data_processor.py",
    framework="FastAPI",
    dependencies=["pandas", "numpy"]
)

result = await claude.refactor_code(
    code=code,
    goal=RefactoringGoalEnum.PERFORMANCE,
    context=context,
    preserve_functionality=True,
    apply_best_practices=True
)
```

### With RAG Patterns

```python
# Patterns automatically retrieved by RAG service
relevant_patterns = [
    {
        "content": "Example of optimized function",
        "metadata": {"complexity": 2}
    }
]

result = await claude.refactor_code(
    code=code,
    goal=RefactoringGoalEnum.PERFORMANCE,
    relevant_patterns=relevant_patterns
)
```

---

## Configuration

### Environment Variables

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxx

# Optional (with defaults)
CLAUDE_MODEL=claude-sonnet-4-5-20250929
CLAUDE_MAX_TOKENS=4096
CLAUDE_TEMPERATURE=0.7
```

### Available Models

| Model | Speed | Quality | Use Case |
|-------|-------|---------|----------|
| `claude-sonnet-4-5-20250929` | Fast | High | General refactoring (default) |
| `claude-opus-4-20250514` | Slower | Highest | Complex refactoring |
| `claude-3-5-haiku-20241022` | Fastest | Good | Simple refactoring |

### Change Model

```bash
# In .env file
CLAUDE_MODEL=claude-opus-4-20250514
```

---

## How Claude Makes Refactoring Decisions

### ReAct Loop (Reasoning + Acting)

```
Iteration 1:
  THOUGHT: "This code uses O(n²) nested loops"
  ACTION: RETRIEVE
  OBSERVATION: "Found similar optimized function using sets"

Iteration 2:
  THOUGHT: "I can apply the set-based pattern"
  ACTION: REFACTOR
  RESULT: Optimized code returned
```

### Decision Criteria

Claude decides to **RETRIEVE** patterns when:
- Code is complex (high cyclomatic complexity)
- Pattern is common (sorting, searching)
- Similar examples would be helpful

Claude decides to **REFACTOR** when:
- Issue is straightforward
- Sufficient context available
- Best practice is well-known

---

## Features

### ✅ What Claude Does

1. **Code Analysis**
   - Detects inefficiencies
   - Identifies code smells
   - Calculates complexity

2. **Refactoring**
   - Optimizes algorithms
   - Improves naming
   - Adds documentation
   - Applies patterns

3. **Reasoning**
   - Explains changes
   - Provides rationale
   - Estimates impact

4. **Context-Aware**
   - Uses file path
   - Considers framework
   - Respects dependencies

### ✅ What's Preserved

- **Functionality** (if `preserve_functionality=true`)
- **Public API** (function signatures)
- **Return values** (same output)
- **Side effects** (maintained behavior)

---

## Error Handling

### Common Errors

#### 1. Invalid API Key

**Error:**
```
ValueError: ANTHROPIC_API_KEY environment variable is required
```

**Fix:**
```bash
# Set API key in .env
ANTHROPIC_API_KEY=your_actual_key_here
```

#### 2. Rate Limit

**Error:**
```
anthropic.RateLimitError: Rate limit exceeded
```

**Fix:**
- Wait a few seconds
- Reduce request frequency
- Upgrade API plan

#### 3. Token Limit

**Error:**
```
anthropic.BadRequestError: max_tokens exceeded
```

**Fix:**
```bash
# Increase in .env
CLAUDE_MAX_TOKENS=8192
```

---

## Testing

### Test Suite

```bash
# Full test suite
python test_claude_api.py

# Individual tests
python -c "
import asyncio
from test_claude_api import test_simple_refactoring
asyncio.run(test_simple_refactoring())
"
```

### Manual Testing

```bash
# Start backend
python main.py

# In another terminal
curl -X POST http://localhost:8000/api/refactor/ \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def test(): return sum([1,2,3])",
    "goal": "readability",
    "context": {"language": "python"}
  }'
```

---

## Performance

### Response Times

| Code Size | Complexity | Time |
|-----------|------------|------|
| < 50 lines | Simple | 1-3s |
| 50-200 lines | Medium | 3-8s |
| > 200 lines | Complex | 8-15s |

### Cost Optimization

```python
# Use faster model for simple refactoring
CLAUDE_MODEL=claude-3-5-haiku-20241022  # Cheaper, faster

# Reduce tokens for previews
CLAUDE_MAX_TOKENS=1024  # For preview endpoint
```

---

## Best Practices

### 1. Set Clear Goals

```python
# Good
goal=RefactoringGoalEnum.PERFORMANCE

# Too vague
goal=RefactoringGoalEnum.BEST_PRACTICES  # What kind?
```

### 2. Provide Context

```python
context = CodeContext(
    language=LanguageEnum.PYTHON,
    file_path="services/auth.py",  # ← Helps Claude understand domain
    framework="FastAPI",
    dependencies=["jwt", "bcrypt"]
)
```

### 3. Enable Functionality Preservation

```python
preserve_functionality=True  # ← Safer refactoring
```

### 4. Review Changes

```python
result = await claude.refactor_code(...)

# Always review
print("Changes:", result['changes_made'])
print("Explanation:", result['explanation'])
print("Confidence:", result['confidence_score'])

# Apply only if confident
if result['confidence_score'] > 0.8:
    apply_changes(result['refactored_code'])
```

---

## Troubleshooting

### Issue: No API key

```bash
cd C:\Beacon\backend
notepad .env
# Set ANTHROPIC_API_KEY
```

### Issue: Import errors

```bash
pip install anthropic python-dotenv
```

### Issue: Service fails to initialize

```python
# Check
python -c "from app.services.claude_service import ClaudeService; ClaudeService()"
```

---

## Summary

✅ **API Key**: Set in `.env` file
✅ **Testing**: Run `test_claude_api.py`
✅ **Endpoints**: `/api/refactor/` and `/api/refactor/preview`
✅ **Goals**: performance, readability, maintainability, security, best_practices
✅ **Integration**: Works with RAG pipeline and ReAct loop
✅ **Production Ready**: Full error handling and validation

**Next Steps:**
1. Set your API key in `.env`
2. Run `python test_claude_api.py`
3. Start using `/api/refactor/` endpoint

🚀 **Claude API is ready for code refactoring!**
