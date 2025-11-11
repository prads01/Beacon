# 🔥 Beacon

AI-powered code refactoring and analysis platform with VSCode extension, Python FastAPI backend, and Next.js web dashboard.

## Architecture

```
Beacon/
├── extension/        # VSCode extension (TypeScript)
├── backend/          # Python FastAPI backend
├── web/              # Next.js web dashboard
├── INTEGRATION.md    # Frontend-Backend integration guide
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
- **Dashboard**: Real-time project metrics and progress tracking
- **AI Chat**: Interactive coding assistant powered by Claude
- **Benchmarks**: Performance tracking and comparison
- **Skills Analysis**: Track coding patterns and skill progression
- **Architecture Visualization**: Codebase structure and dependencies
- **Historical Tracking**: View all past refactorings and benchmarks

## Quick Start

### Prerequisites
- Node.js >= 18
- Python >= 3.8
- VSCode >= 1.80 (for extension)
- Anthropic API key
- Firebase account (for database)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/Beacon.git
cd Beacon

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY and Firebase credentials

# Frontend setup
cd ../web
npm install  # or: pnpm install
# .env.local is auto-created with default values
```

### Running

**Option A: Using the startup script (Recommended)**
```bash
./start-dev.sh
```

**Option B: Manual start**
```bash
# Terminal 1: Start backend
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py

# Terminal 2: Start web dashboard
cd web
npm run dev

# Terminal 3: (Optional) Launch VSCode extension
cd extension
code .
# Press F5 to launch Extension Development Host
```

### Access

- **Web Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Testing the Connection

```bash
node test-connection.js
```

## Documentation

- **[Integration Guide](INTEGRATION.md)** - Detailed frontend-backend integration guide
- **[Extension README](extension/README.md)** - VSCode extension documentation
- **[Backend README](backend/README.md)** - Backend API documentation
- **[Web README](web/README.md)** - Frontend documentation

## Technologies

### Extension
- TypeScript
- VSCode Extension API
- Axios

### Backend
- FastAPI (Python web framework)
- Anthropic Claude API (AI analysis)
- Google Firestore (Database)
- ChromaDB (Vector store for RAG)
- JWT + GitHub OAuth (Authentication)

### Web
- Next.js 14 (React framework)
- React 19 + TypeScript
- Tailwind CSS (Styling)
- Radix UI (Component library)
- Recharts (Data visualization)

## License

MIT License
