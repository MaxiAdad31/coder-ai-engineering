#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3.12 -c 'import sys; assert sys.version_info[:2] == (3,12)'
if [ ! -d .venv ]; then python3.12 -m venv .venv; fi
PY=.venv/bin/python
"$PY" -c 'import sys; assert sys.version_info[:2] == (3,12)'
git check-ignore -q .venv/ || { echo "ERROR: .venv no ignorado"; exit 1; }
git check-ignore -q .env || { echo "ERROR: .env no ignorado"; exit 1; }
# Resolver locks en entorno limpio, sin contaminar con paquetes locales.
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
python3.12 -m venv "$TMP/runtime"
python3.12 -m venv "$TMP/dev"
"$TMP/runtime/bin/python" -m pip install -r requirements.in
"$TMP/runtime/bin/python" -m pip freeze > "$TMP/runtime.txt"
"$TMP/dev/bin/python" -m pip install -r "$TMP/runtime.txt" -r requirements-dev.in
"$TMP/dev/bin/python" -m pip freeze > "$TMP/dev.txt"
"$PY" -m pip install -r "$TMP/dev.txt"
"$PY" -m pip check
"$PY" -m pytest tests/test_environment.py
"$PY" -m ruff check tests/test_environment.py
cp "$TMP/runtime.txt" requirements.txt
{ echo '-r requirements.txt'; grep -Fvx -f "$TMP/runtime.txt" "$TMP/dev.txt" || true; } > requirements-dev.txt
"$PY" -m pip show openai anthropic pydantic python-dotenv pytest pytest-asyncio pytest-cov ruff | grep -E '^(Name|Version):'
echo 'DEVELOPMENT ENVIRONMENT: SUCCESS'
