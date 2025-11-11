# FlowState

AI-powered code refactoring and benchmarking system with VSCode extension, Python FastAPI backend, and React web dashboard.

## Architecture

```
flowstate/
├── extension/        # VSCode extension (TypeScript)
├── backend/          # Python FastAPI backend
├── web/              # React web dashboard
└── README.md
```

## Features

### VSCode Extension
- **Idle Detection**: Automatically detects when you're stuck coding
- **Code Analysis**: Extracts current file context and surrounding code
- **AI Suggestions**: Real-time refactoring suggestions in editor
- **Diff Application**: Apply AI suggestions directly to your code

### Backend API
- **Claude AI Integration**: Advanced code analysis and refactoring
- **RAG System**: Context-aware suggestions using LangChain + ChromaDB
- **Benchmarking**: Automated performance testing and comparison
- **Code Analysis**: AST parsing, complexity metrics, anti-pattern detection

### Web Dashboard
- **Side-by-side Comparison**: Visual diff of original vs refactored code
- **Performance Metrics**: Execution time, memory usage, CPU metrics
- **Interactive Charts**: Visualize improvements with Recharts
- **Historical Tracking**: View all past refactorings and benchmarks

## Quick Start

### Prerequisites
- Node.js >= 18
- Python >= 3.10
- VSCode >= 1.80
- Anthropic API key

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd flowstate

# Install all dependencies
npm run install:all

# Configure environment
cd backend
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Running

```bash
# Terminal 1: Start backend
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py

# Terminal 2: Start web dashboard
cd web
npm run dev

# Terminal 3: Launch VSCode extension
cd extension
code .
# Press F5 to launch Extension Development Host
```

### Access

- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Web Dashboard**: http://localhost:5173

## Project Structure

See individual README files in each directory:
- [Extension README](extension/README.md)
- [Backend README](backend/README.md)
- [Web README](web/README.md)

## Development

### Backend Development
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload
```

### Web Development
```bash
cd web
npm run dev
```

### Extension Development
```bash
cd extension
npm run watch
# Then press F5 in VSCode to test
```

## API Endpoints

- `GET /health` - Health check
- `POST /api/analyze` - Analyze code for issues
- `POST /api/refactor` - Get AI refactoring suggestions
- `POST /api/benchmark` - Benchmark code performance
- `GET /api/benchmarks` - List all benchmarks
- `GET /api/benchmark/{id}` - Get specific benchmark

## Technologies

### Extension
- TypeScript
- VSCode Extension API
- Axios for HTTP

### Backend
- FastAPI
- Anthropic Claude API
- LangChain + ChromaDB (RAG)
- Psutil (benchmarking)
- AST parsing

### Web
- React 18
- TypeScript
- Vite
- Tailwind CSS
- React Query
- Recharts
- Diff2HTML

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions, please open a GitHub issue.
