# Beacon Backend API

AI-powered code refactoring and analysis platform with unified Firebase Firestore database.

## 🎯 Overview

The Beacon backend provides a comprehensive API for:
- **AI Code Refactoring**: Claude-powered refactoring with RAG and ReAct loops
- **Code Analysis**: Static analysis, complexity metrics, issue detection
- **Performance Benchmarking**: Execution time and memory usage comparison
- **Skill Mapping**: Developer skill tracking and career insights
- **Architecture Visualization**: Project structure analysis and dependency graphs
- **Project Management**: Projects, todos, chat, and notifications
- **User Authentication**: GitHub OAuth with JWT tokens

## 🛠 Tech Stack

- **Framework**: FastAPI (async)
- **AI Model**: Anthropic Claude Sonnet 4.5
- **Database**: Firebase Firestore (unified cloud database)
- **Vector DB**: ChromaDB (for RAG)
- **Authentication**: GitHub OAuth + JWT
- **Code Analysis**: Radon, AST parsing
- **Language**: Python 3.12+

## Project Structure

```
backend/
├── main.py                 # FastAPI app initialization
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── app/
│   ├── __init__.py
│   ├── models/
│   │   └── schemas.py     # Pydantic models
│   ├── routers/
│   │   ├── analyze.py     # Analysis endpoints
│   │   ├── benchmark.py   # Benchmarking endpoints
│   │   ├── refactor.py    # Refactoring endpoints
│   │   ├── refactor_v2.py # Continuous refactor (all features)
│   │   └── history.py     # History retrieval endpoints
│   ├── services/
│   │   ├── claude_service.py          # Claude API integration
│   │   ├── code_analyzer.py           # Code analysis logic
│   │   ├── benchmark_runner.py        # Performance testing
│   │   ├── refactor_engine.py         # Refactoring validation
│   │   ├── rag_service.py             # RAG pattern retrieval
│   │   ├── firebase_service.py        # Firebase cloud storage
│   │   └── continuous_refactor.py     # Unified refactor service
│   ├── database/
│   │   └── vector_store.py        # ChromaDB wrapper
│   └── utils/
│       ├── logger.py              # Logging configuration
│       └── helpers.py             # Utility functions
```

## Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager
- **Anthropic API key** (required)
- **Firebase Firestore project** (required - this is the database)
- **GitHub OAuth App** (required for authentication)

### Quick Start

1. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set up environment**:
   ```bash
   cp .env.example .env
   ```

3. **Configure `.env` file** with your credentials:

   ```env
   # Get from: https://console.anthropic.com/settings/keys
   ANTHROPIC_API_KEY=your_anthropic_api_key_here

   # Generate with: python -c "import secrets; print(secrets.token_urlsafe(32))"
   JWT_SECRET_KEY=your_generated_secret_key

   # Get from: https://github.com/settings/developers
   GITHUB_CLIENT_ID=your_github_client_id
   GITHUB_CLIENT_SECRET=your_github_client_secret
   GITHUB_REDIRECT_URI=http://localhost:3000/auth/callback

   # Firebase Firestore (see setup below)
   FIREBASE_SERVICE_ACCOUNT_KEY=./firebase-service-account.json
   ```

4. **Set up Firebase Firestore** (required):
   - Go to https://console.firebase.google.com/
   - Create project
   - Enable Cloud Firestore
   - Download service account key
   - Save as `firebase-service-account.json` in backend directory

5. **Set up GitHub OAuth**:
   - Go to https://github.com/settings/developers
   - Create new OAuth App
   - Homepage URL: `http://localhost:3000`
   - Callback URL: `http://localhost:3000/auth/callback`
   - Copy Client ID and Secret to `.env`

### Running the Server

**Development mode** (with auto-reload):
```bash
python main.py
```

**Production mode** (with uvicorn):
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, access interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Code Analysis

**POST** `/api/analyze/`
- Analyze code complexity and detect issues
- Returns metrics, issues, and AI suggestions

**POST** `/api/analyze/quick`
- Quick analysis without AI suggestions

### Refactoring

**POST** `/api/refactor/`
- Refactor code with specified goal
- Goals: performance, readability, maintainability, security, best_practices

**POST** `/api/refactor/preview`
- Preview refactoring changes without full analysis

### Benchmarking

**POST** `/api/benchmark/`
- Run performance benchmark comparing original and refactored code

**GET** `/api/benchmark/{id}`
- Retrieve specific benchmark result

**GET** `/api/benchmark/`
- List all benchmark results (paginated)

**DELETE** `/api/benchmark/{id}`
- Delete benchmark result

## Example Usage

### Analyze Code

```bash
curl -X POST "http://localhost:8000/api/analyze/" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def factorial(n):\n    if n == 0:\n        return 1\n    return n * factorial(n-1)",
    "context": {
      "language": "python"
    },
    "include_suggestions": true
  }'
```

### Refactor Code

```bash
curl -X POST "http://localhost:8000/api/refactor/" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def factorial(n):\n    if n == 0:\n        return 1\n    return n * factorial(n-1)",
    "goal": "performance",
    "context": {
      "language": "python"
    }
  }'
```

### Run Benchmark

```bash
curl -X POST "http://localhost:8000/api/benchmark/" \
  -H "Content-Type: application/json" \
  -d '{
    "original_code": "def sum_list(lst):\n    total = 0\n    for x in lst:\n        total += x\n    return total",
    "refactored_code": "def sum_list(lst):\n    return sum(lst)",
    "iterations": 100,
    "context": {
      "language": "python"
    }
  }'
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Anthropic API key | Required |
| `HOST` | Server host | 0.0.0.0 |
| `PORT` | Server port | 8000 |
| `DEBUG` | Debug mode | True |
| `CORS_ORIGINS` | Allowed CORS origins | http://localhost:3000 |
| `CLAUDE_MODEL` | Claude model ID | claude-sonnet-4-5-20250929 |
| `CLAUDE_MAX_TOKENS` | Max tokens per request | 4096 |
| `LOG_LEVEL` | Logging level | INFO |
| `CHROMA_PERSIST_DIRECTORY` | ChromaDB storage path | ./chroma_db |

## Development

### Running Tests

```bash
pytest
```

### Code Quality

The backend includes:
- Type hints throughout
- Comprehensive error handling
- Structured logging
- Input validation with Pydantic
- API documentation

### Adding New Features

1. **Create router** in `app/routers/`
2. **Define schemas** in `app/models/schemas.py`
3. **Implement service** in `app/services/`
4. **Register router** in `main.py`

## Security Considerations

### Current Implementation

- Input validation with Pydantic
- CORS configuration
- Environment variable management
- Basic credential detection

### TODO: Production Enhancements

- [ ] Authentication/Authorization (JWT tokens)
- [ ] Rate limiting
- [ ] Request size limits
- [ ] Code execution sandboxing (Docker containers)
- [ ] API key management
- [ ] SQL injection prevention (when database added)
- [ ] XSS protection

## Performance Notes

### Execution Safety

The benchmark runner includes:
- Timeout limits (default 30s)
- Memory usage monitoring
- Isolated execution environment

### TODO: Advanced Features

- [ ] Distributed benchmark execution
- [ ] Persistent result storage (PostgreSQL)
- [ ] Real-time progress tracking
- [ ] Batch processing queue
- [ ] Caching layer (Redis)

## Logging

Logs are written to:
- **Console**: INFO level and above
- **File**: `app.log` (all levels, with rotation)

Log format: `YYYY-MM-DD HH:MM:SS - module - LEVEL - message`

## Troubleshooting

### Common Issues

**ChromaDB initialization fails**
- Ensure write permissions for `CHROMA_PERSIST_DIRECTORY`
- Check disk space availability

**Claude API errors**
- Verify `ANTHROPIC_API_KEY` is set correctly
- Check API rate limits
- Ensure internet connectivity

**Benchmark timeouts**
- Reduce `iterations` count
- Increase `MAX_EXECUTION_TIME` in `.env`
- Optimize code before benchmarking

## Contributing

1. Follow existing code structure
2. Add type hints to all functions
3. Include docstrings (Google style)
4. Update tests for new features
5. Run linting before committing

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [Create an issue](https://github.com/yourusername/beacon/issues)
- Documentation: See `/docs` endpoint when server is running
