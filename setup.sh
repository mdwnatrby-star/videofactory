#!/usr/bin/env bash
# One command from a fresh clone to a verified install: ./setup.sh
# Installs the two Python packages, checks node/ffmpeg/chrome, runs the self-check. Needs no secrets and no network except pip.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt || python3 -m pip install --break-system-packages -r requirements.txt
python3 vf.py selfcheck
