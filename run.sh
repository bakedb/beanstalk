#!/bin/bash
set -e

if [[ "$PWD" == */src ]]; then
echo "Please run the script from the root of the project, not inside 'src/'." >&2
exit 1
fi

if [[ ! -d venv ]]; then
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
fi

source venv/bin/activate
python src/main.py "$@"