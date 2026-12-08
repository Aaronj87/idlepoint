#!/usr/bin/env bash
# Start Idlepoint. Creates a virtual environment on first run.
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi
echo "Idlepoint is starting at http://127.0.0.1:5000"
.venv/bin/python app.py
