#!/usr/bin/env bashcho
set -euo pipefail

# Beacon starter script (bash)
# - Checks dependencies (Python 3.10+, pip)
# - Ensures backend/.env
# - Creates venv and installs requirements
# - Starts backend and opens API docs

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$SCRIPT_DIR"
BACKEND_DIR="$REPO_ROOT/backend"
VENV_DIR="$BACKEND_DIR/.venv"
ENV_FILE="$BACKEND_DIR/.env"
ENV_EXAMPLE="$BACKEND_DIR/.env.example"
BACKEND_ENTRY="$BACKEND_DIR/main.py"
API_HEALTH_URL=""
API_DOCS_URL=""

SKIP_INSTALL=false
NO_BROWSER=false
START_FRONTEND=false
FRONTEND_PORT=""

for arg in "$@"; do
  case "$arg" in
    --skip-install) SKIP_INSTALL=true ;;
    --no-browser) NO_BROWSER=true ;;
    --start-frontend) START_FRONTEND=true ;;
    --frontend-port)
      shift
      FRONTEND_PORT="${1:-}"
      if [[ -z "$FRONTEND_PORT" ]]; then echo "--frontend-port requires a value" >&2; exit 2; fi
      ;;
    -h|--help)
      cat <<EOF
Usage: ./start.sh [--skip-install] [--no-browser] [--start-frontend] [--frontend-port <port>]

Options:
  --skip-install  Skip pip install (use existing venv deps)
  --no-browser      Do not open browser after startup
  --start-frontend    If frontend exists, start its dev server and open it
  --frontend-port N   Force frontend dev port (e.g., 3000 or 5173)
EOF
      exit 0
      ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

info() { printf "[INFO] %s\n" "$*"; }
warn() { printf "[WARN] %s\n" "$*" 1>&2; }
err()  { printf "[ERROR] %s\n" "$*" 1>&2; }

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || { err "Required command '$1' not found in PATH"; exit 1; }
}

# Resolve a usable python executable and version
resolve_python() {
  local py_candidates=(python3 python)
  for c in "${py_candidates[@]}"; do
    if command -v "$c" >/dev/null 2>&1; then
      local ver
      ver="$($c -c 'import sys; print("%d.%d.%d"%sys.version_info[:3])' 2>/dev/null || true)"
      if [[ -n "$ver" ]]; then
        echo "$c|$ver"
        return 0
      fi
    fi
  done
  return 1
}

version_ge() {
  # returns 0 if $1 >= $2 using sort -V
  [[ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -n1)" == "$1" ]]
}

info "Checking Python..."
if ! py_info=$(resolve_python); then
  err "Python 3.10+ is required. Please install Python."; exit 1
fi
PY_EXEC="${py_info%%|*}"
PY_VER="${py_info##*|}"
if ! version_ge "$PY_VER" "3.10.0"; then
  err "Detected $PY_EXEC $PY_VER. Python 3.10+ is required."; exit 1
fi
info "Using $PY_EXEC ($PY_VER)"

info "Checking pip..."
if ! "$PY_EXEC" -m pip --version >/dev/null 2>&1; then
  err "pip not available for $PY_EXEC. Please install pip."; exit 1
fi

# curl required for health checks; jq optional for pretty printing
require_cmd curl || true
if ! command -v curl >/dev/null 2>&1; then
  err "curl is required for health checks. Please install curl."; exit 1
fi
if command -v jq >/dev/null 2>&1; then
  HAVE_JQ=1
else
  HAVE_JQ=0
fi

# Ensure .env exists
if [[ ! -f "$ENV_FILE" ]]; then
  if [[ -f "$ENV_EXAMPLE" ]]; then
    warn "backend/.env not found. Copying from .env.example"
    cp "$ENV_EXAMPLE" "$ENV_FILE"
  else
    warn "backend/.env missing (some features may be disabled)."
  fi
fi

# Quick .env sanity warnings
if [[ -f "$ENV_FILE" ]]; then
  if grep -q '^ANTHROPIC_API_KEY=your_anthropic_api_key_here' "$ENV_FILE" 2>/dev/null; then
    warn "ANTHROPIC_API_KEY appears to be a placeholder. Claude features may not work."
  fi
  if ! grep -q '^CORS_ORIGINS=' "$ENV_FILE" 2>/dev/null; then
    warn "CORS_ORIGINS not set; default will be http://localhost:3000"
  fi
fi

# Create venv if missing
if [[ ! -d "$VENV_DIR" ]]; then
  info "Creating virtual environment at $VENV_DIR"
  "$PY_EXEC" -m venv "$VENV_DIR"
fi

# Activate venv
if [[ -f "$VENV_DIR/bin/activate" ]]; then
  # shellcheck source=/dev/null
  source "$VENV_DIR/bin/activate"
else
  err "Failed to find venv activation script at $VENV_DIR/bin/activate"; exit 1
fi

# Install dependencies
if [[ "$SKIP_INSTALL" != true ]]; then
  if [[ ! -f "$BACKEND_DIR/requirements.txt" ]]; then
    err "backend/requirements.txt not found"; exit 1
  fi
  info "Upgrading pip"
  python -m pip install --upgrade pip >/dev/null || warn "pip upgrade failed; continuing"
  info "Installing backend dependencies"
  python -m pip install -r "$BACKEND_DIR/requirements.txt"
fi

# Read HOST/PORT from backend .env if present
BACKEND_HOST="0.0.0.0"
BACKEND_PORT="8000"
if [[ -f "$ENV_FILE" ]]; then
  # Grep simple KEY=VALUE lines (no export)
  _h=$(grep -E '^HOST=' "$ENV_FILE" | tail -n1 | cut -d'=' -f2- || true)
  _p=$(grep -E '^PORT=' "$ENV_FILE" | tail -n1 | cut -d'=' -f2- || true)
  [[ -n "${_h:-}" ]] && BACKEND_HOST="$_h"
  [[ -n "${_p:-}" ]] && BACKEND_PORT="$_p"
fi

# For browsing, prefer localhost if HOST is 0.0.0.0 or 0:0:0:0
BROWSE_HOST="$BACKEND_HOST"
if [[ "$BACKEND_HOST" == "0.0.0.0" || "$BACKEND_HOST" == "::" || -z "$BACKEND_HOST" ]]; then
  BROWSE_HOST="localhost"
fi

API_HEALTH_URL="http://$BROWSE_HOST:$BACKEND_PORT/health"
API_DOCS_URL="http://$BROWSE_HOST:$BACKEND_PORT/docs"

# Start backend
if [[ ! -f "$BACKEND_ENTRY" ]]; then
  err "Backend entry not found: $BACKEND_ENTRY"; exit 1
fi
info "Starting backend (FastAPI)"
python "$BACKEND_ENTRY" > "$BACKEND_DIR/app.log" 2>&1 &
BACKEND_PID=$!

cleanup() {
  info "Stopping backend (pid=$BACKEND_PID)"
  kill "$BACKEND_PID" >/dev/null 2>&1 || true
  if [[ -n "${FRONTEND_PID:-}" ]]; then
    info "Stopping frontend (pid=$FRONTEND_PID)"
    kill "$FRONTEND_PID" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT INT TERM

# Wait for health
wait_for_url() {
  local url="$1"; local timeout="${2:-30}"; local start now
  start=$(date +%s)
  while true; do
    if curl -sf "$url" >/dev/null 2>&1; then return 0; fi
    now=$(date +%s)
    if (( now - start >= timeout )); then return 1; fi
    sleep 0.5
  done
}

info "Waiting for API health at $API_HEALTH_URL"
if wait_for_url "$API_HEALTH_URL" 30; then
  info "Backend is up."
  if [[ "$NO_BROWSER" != true ]]; then
    info "Opening $API_DOCS_URL"
    # Try to open the browser depending on platform
    if command -v xdg-open >/dev/null 2>&1; then
      xdg-open "$API_DOCS_URL" >/dev/null 2>&1 || true
    elif command -v open >/dev/null 2>&1; then
      open "$API_DOCS_URL" >/dev/null 2>&1 || true
    elif grep -qi microsoft /proc/version 2>/dev/null; then
      # WSL fallback via Windows default browser
      /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile start "$API_DOCS_URL" >/dev/null 2>&1 || true
    else
      warn "Could not detect a way to open the browser automatically."
      echo "$API_DOCS_URL"
    fi
  fi
else
  warn "Backend health did not respond in time. You can open $API_DOCS_URL manually."
fi

# Quick backend preview
info "Backend preview (GET /)"
if resp=$(curl -sSf "http://$BROWSE_HOST:$BACKEND_PORT/" 2>/dev/null); then
  if [[ "$HAVE_JQ" -eq 1 ]]; then echo "$resp" | jq .; else echo "$resp"; fi
else
  warn "Failed to GET /"
fi

info "Backend health (GET /health)"
if resp=$(curl -sSf "$API_HEALTH_URL" 2>/dev/null); then
  if [[ "$HAVE_JQ" -eq 1 ]]; then echo "$resp" | jq .; else echo "$resp"; fi
fi

# Frontend detection and optional startup (web or frontend/code)
FRONTEND_DIR=""
if [[ -d "$REPO_ROOT/web" ]]; then
  FRONTEND_DIR="$REPO_ROOT/web"
elif [[ -d "$REPO_ROOT/frontend/code" ]]; then
  FRONTEND_DIR="$REPO_ROOT/frontend/code"
fi

FRONTEND_LOG=""
FRONTEND_URL=""
if [[ -n "$FRONTEND_DIR" ]]; then
  info "Frontend detected at $FRONTEND_DIR"
  if [[ "$START_FRONTEND" == true ]]; then
    if command -v npm >/dev/null 2>&1; then
      # Choose package manager based on lockfiles and availability
      PKG_MGR="npm"
      if [[ -f "$FRONTEND_DIR/pnpm-lock.yaml" ]] && command -v pnpm >/dev/null 2>&1; then
        PKG_MGR="pnpm"
      elif [[ -f "$FRONTEND_DIR/yarn.lock" ]] && command -v yarn >/dev/null 2>&1; then
        PKG_MGR="yarn"
      fi
      FRONTEND_LOG="$FRONTEND_DIR/dev.log"
      # Decide port default: Next.js (web) -> 3000, Vite (frontend/code) -> 5173
      if [[ -z "$FRONTEND_PORT" ]]; then
        if [[ "$FRONTEND_DIR" == "$REPO_ROOT/web" ]]; then
          FRONTEND_PORT=3000
        else
          FRONTEND_PORT=5173
        fi
      fi
      FRONTEND_URL="http://localhost:$FRONTEND_PORT"
      info "Starting frontend dev server with $PKG_MGR on port $FRONTEND_PORT (logs -> $FRONTEND_LOG)"
      (
        cd "$FRONTEND_DIR" && \
        case "$PKG_MGR" in \
          pnpm) pnpm install && PORT=$FRONTEND_PORT pnpm dev ;; \
          yarn) yarn install && PORT=$FRONTEND_PORT yarn dev ;; \
          *) npm install && PORT=$FRONTEND_PORT npm run dev ;; \
        esac
      ) >"$FRONTEND_LOG" 2>&1 &
      FRONTEND_PID=$!

      # Try common dev URLs
      # Probe primary port, then a few alternates if Next picked another
      PROBE_URLS=("$FRONTEND_URL" "http://localhost:3000" "http://localhost:3001" "http://localhost:5173")
      for url in "${PROBE_URLS[@]}"; do
        [[ -z "$url" ]] && continue
        info "Waiting for frontend at $url"
        if wait_for_url "$url" 240; then
          info "Frontend is up at $url"
          if [[ "$NO_BROWSER" != true ]]; then
            if command -v xdg-open >/dev/null 2>&1; then xdg-open "$url" >/dev/null 2>&1 || true
            elif command -v open >/dev/null 2>&1; then open "$url" >/dev/null 2>&1 || true
            elif grep -qi microsoft /proc/version 2>/dev/null; then /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile start "$url" >/dev/null 2>&1 || true
            fi
          fi
          break
        fi
      done
      # If still not reachable, attempt to parse URL from dev log
      if ! wait_for_url "$FRONTEND_URL" 1; then
        if [[ -f "$FRONTEND_LOG" ]]; then
          parsed_url=$(grep -Eo 'http://localhost:[0-9]+' "$FRONTEND_LOG" | tail -n1 || true)
          if [[ -n "$parsed_url" ]]; then
            info "Detected frontend URL from logs: $parsed_url"
            if [[ "$NO_BROWSER" != true ]]; then
              if command -v xdg-open >/dev/null 2>&1; then xdg-open "$parsed_url" >/dev/null 2>&1 || true
              elif command -v open >/dev/null 2>&1; then open "$parsed_url" >/dev/null 2>&1 || true
              elif grep -qi microsoft /proc/version 2>/dev/null; then /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile start "$parsed_url" >/dev/null 2>&1 || true
              fi
            fi
          else
            warn "Could not detect frontend URL. Check $FRONTEND_LOG for details."
          fi
        fi
      fi
    else
      warn "npm not found. Cannot start frontend."
    fi
  else
    warn "Use --start-frontend to run the frontend dev server."
  fi
else
  warn "No frontend found (frontend/code missing)."
fi

info "Tailing backend logs (Ctrl+C to stop)"
tail -f "$BACKEND_DIR/app.log" --pid "$BACKEND_PID" 2>/dev/null || wait "$BACKEND_PID"
