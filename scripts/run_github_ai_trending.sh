#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"
PYTHON_BIN="$(command -v python3)"
"$PYTHON_BIN" "$SCRIPT_DIR/github_ai_trending.py"
