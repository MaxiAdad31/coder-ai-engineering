#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
"$PY" -c 'import sys; assert sys.version_info[:2] == (3,12); print(sys.version)'
"$PY" -m pip check
"$PY" -m ruff check .
"$PY" -m pytest --cov=llm_client --cov=main --cov-report=term-missing --cov-fail-under=85
git check-ignore .env .venv/ >/dev/null
if git ls-files -- .env .venv/ | grep -q .; then
  echo 'FAIL: sensitive paths tracked'; exit 1
fi
git status --short --branch
git log -5 --oneline
echo 'LOCAL QUALITY GATES: PASS (manual secret review and CI pending)'
