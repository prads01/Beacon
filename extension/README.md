# Beacon Code Assistant - VSCode Extension

AI-powered code refactoring directly in VSCode using Claude API and advanced code analysis.

## Features

### 🚀 AI-Powered Refactoring
- Refactor code with multiple goals: readability, performance, security, maintainability
- Powered by Claude Sonnet 4.5 for intelligent suggestions
- Continuous refactoring with all features linked (RAG, complexity analysis, validation)

### 📊 Code Analysis
- Complexity metrics (cyclomatic, cognitive, maintainability index)
- Code issue detection
- Security concern identification
- AI-generated improvement suggestions

### 📜 Refactoring History
- Cloud storage with Firebase Firestore
- View past refactorings
- Track improvements over time
- Search and filter history

### 🔍 Diff Viewer
- Side-by-side comparison of original vs refactored code
- Detailed change explanations
- Apply or cancel refactorings

## Installation

### Prerequisites

1. **Backend Running**: The Beacon backend must be running
   ```bash
   cd C:\Beacon\backend
   python main.py
   ```

2. **Claude API Key**: Configure in backend/.env
   ```
   ANTHROPIC_API_KEY=your_key_here
   ```

### Install Extension

1. Open VSCode
2. Press `F5` to launch Extension Development Host (or package the extension)
3. Or install from .vsix file

## Usage

### Analyze Code

**Command**: `Beacon: Analyze Current Code` or `Ctrl+Shift+A` (Cmd+Shift+A on Mac)

Analyzes your code and shows:
- Complexity metrics
- Issues found
- Improvement suggestions

### Refactor Code

**Command**: `Beacon: Refactor Current Code` or `Ctrl+Shift+R` (Cmd+Shift+R on Mac)

1. Select refactoring goal:
   - `readability`: Make code clearer and more understandable
   - `performance`: Optimize for speed and efficiency
   - `maintainability`: Improve code structure
   - `security`: Fix security vulnerabilities
   - `best_practices`: Apply language-specific best practices

2. View diff showing changes
3. Apply or cancel refactoring

### View History

**Command**: `Beacon: Show Refactoring History`

View all past refactorings with:
- Timestamp
- Language and goal
- Confidence scores
- Complexity improvements
- Detailed views

### Configuration

Access settings via **Command Palette** → `Beacon: Configure Settings`

#### Settings

```json
{
  // Backend API endpoint
  "beacon.apiEndpoint": "http://localhost:8000",

  // Default refactoring goal
  "beacon.refactoringGoal": "readability",

  // Show diff before applying
  "beacon.showDiff": true,

  // Show notifications
  "beacon.showNotifications": true,

  // Enable detailed logging
  "beacon.enableLogging": false
}
```

## Commands

| Command | Keybinding | Description |
|---------|-----------|-------------|
| `Beacon: Analyze Current Code` | `Ctrl+Shift+A` | Analyze code quality |
| `Beacon: Refactor Current Code` | `Ctrl+Shift+R` | Refactor with AI |
| `Beacon: Benchmark Current Code` | - | Performance benchmarking |
| `Beacon: Show Refactoring History` | - | View past refactorings |
| `Beacon: Open Dashboard` | - | Open web dashboard |
| `Beacon: Configure Settings` | - | Open extension settings |

## How It Works

### Refactoring Pipeline

```
1. Extract Code Context
   ↓
2. Send to Backend API
   ↓
3. Backend Process:
   - Analyze complexity
   - Retrieve similar patterns (RAG)
   - Run Claude AI with ReAct loop
   - Validate refactoring
   - Store in Firebase
   ↓
4. Show Diff in VSCode
   ↓
5. User Approves
   ↓
6. Apply to Editor
```

### What Gets Sent to Backend

- **Code**: Selected text or entire file
- **Language**: Detected from file type
- **File Path**: Relative path in workspace
- **Framework**: Auto-detected (FastAPI, React, etc.)
- **Dependencies**: Extracted from imports

### What You Get Back

- **Refactored Code**: Improved version
- **Changes Made**: List of modifications
- **Explanation**: Why changes were made
- **Confidence Score**: AI confidence (0-1)
- **Complexity Metrics**: Before & after comparison
- **Firebase ID**: Stored in history

## Examples

### Example 1: Readability Refactoring

**Before:**
```python
def p(d):
    r = []
    for k in d:
        if d[k] > 0:
            r.append(k)
    return r
```

**After:**
```python
def get_positive_keys(data: dict) -> list:
    """Extract keys with positive values."""
    return [key for key, value in data.items() if value > 0]
```

**Changes**:
- Renamed variables for clarity
- Added type hints
- Added docstring
- Used list comprehension

### Example 2: Performance Refactoring

**Before:**
```python
def find_max(items):
    max_val = items[0]
    for i in range(1, len(items)):
        if items[i] > max_val:
            max_val = items[i]
    return max_val
```

**After:**
```python
def find_max(items: list) -> any:
    """Find maximum value efficiently."""
    return max(items)
```

**Changes**:
- Used built-in `max()` function
- Added type hints
- Added docstring

## Troubleshooting

### Backend Not Responding

**Error**: `Cannot connect to Beacon API`

**Fix**:
1. Check backend is running: `http://localhost:8000/health`
2. Verify `beacon.apiEndpoint` setting
3. Check firewall settings

### API Key Not Configured

**Error**: `ANTHROPIC_API_KEY environment variable is required`

**Fix**:
1. Open `backend/.env`
2. Set `ANTHROPIC_API_KEY=your_key`
3. Restart backend

### Low Confidence Score

**Warning**: `Low confidence (45%). Continue anyway?`

**What it means**:
- AI is uncertain about suggested changes
- Changes may not be optimal

**Options**:
- Cancel and try different goal
- Proceed with caution
- Analyze code first to see issues

### Firebase History Not Working

**Info**: `Firebase storage disabled`

**Effect**:
- History not saved in cloud
- Only in-memory history

**Fix**:
- Follow `backend/FIREBASE_SETUP.md`
- Optional - extension works without it

## Development

### Build Extension

```bash
cd extension
npm install
npm run compile
```

### Run in Development

```bash
# Press F5 in VSCode with extension folder open
# Or use:
npm run watch
```

### Package Extension

```bash
npm install -g vsce
vsce package
```

## Architecture

```
VSCode Extension
    ↓
Beacon API Client (Axios)
    ↓
Backend API (FastAPI)
    ↓
┌────────────────────────────────┐
│ Continuous Refactor Service   │
│  • Claude API                  │
│  • RAG Pipeline                │
│  • ReAct Loop                  │
│  • Code Analysis               │
│  • Validation                  │
│  • Firebase Storage            │
└────────────────────────────────┘
```

## Keyboard Shortcuts

### Windows/Linux
- **Analyze**: `Ctrl+Shift+A`
- **Refactor**: `Ctrl+Shift+R`

### Mac
- **Analyze**: `Cmd+Shift+A`
- **Refactor**: `Cmd+Shift+R`

## Requirements

- VSCode 1.80.0 or higher
- Beacon backend running
- Claude API key configured
- Node.js 16.x or higher (for development)

## Extension Settings

Access via **File** → **Preferences** → **Settings** → Search for "Beacon"

## Support

- Check logs: **View** → **Output** → Select "Beacon"
- Backend logs: `backend/app.log`
- Health check: `/api/refactor-v2/health`

## License

MIT License

## Credits

- Powered by [Anthropic Claude](https://www.anthropic.com/)
- Uses [Firebase Firestore](https://firebase.google.com/) for history storage
- Built with [FastAPI](https://fastapi.tiangolo.com/)

---

**Happy Refactoring!** 🚀
