#!/usr/bin/env bash
# Usage: ./run.sh STORY.json STYLE [VOICE.wav|--placeholder] [OUT_DIR]
# STYLE: documentary | infographic | news | stick
# Optional env: PLATFORM=tiktok|reels|shorts  MUSIC=bed.wav
set -euo pipefail
cd "$(dirname "$0")/.."
STORY=${1:?story json}; STYLE=${2:?style}; VOICE=${3:---placeholder}; OUT=${4:-build/$(basename "$STORY" .json)_$STYLE}
if [ "$VOICE" = "--placeholder" ]; then V="--placeholder-voice"; else V="--voice $VOICE"; fi
python3 vf.py render --story "$STORY" --style "$STYLE" $V ${PLATFORM:+--platform $PLATFORM} ${MUSIC:+--music $MUSIC} --out "$OUT"
