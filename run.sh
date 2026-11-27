#!/bin/bash
set -e

if [[ ! -d venv ]]; then
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
fi

if 

source venv/bin/activate
python src/main.py "$@"