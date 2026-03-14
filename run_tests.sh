#!/bin/bash
# Run tests. Uses venv if it exists.
cd "$(dirname "$0")"
if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
fi
python -m pytest apps/courses/tests/ "$@"
