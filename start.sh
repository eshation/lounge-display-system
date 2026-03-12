#!/bin/bash
cd /root/.openclaw/workspace/projects/lounge-display-system
export FLASK_APP=src/app_simple.py
export FLASK_ENV=production
python3 src/app_simple.py
