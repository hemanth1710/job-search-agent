#!/bin/bash
set -e
echo "Installing dependencies..."
pip install -r requirements.txt
echo "Starting Job Search Agent API..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
