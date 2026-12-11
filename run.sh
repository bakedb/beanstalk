#!/bin/bash
set -e

if [[ ! -d venv ]]; then
echo "No virtual environment has been detected. Please run setup.sh first."
else
source venv/bin/activate
if [[ "$1" == "debug" ]]; then
python app.py "$@"
else
PORT="${1:-8000}"
exec gunicorn --bind="0.0.0.0:${PORT}" wsgi:app
fi
fi