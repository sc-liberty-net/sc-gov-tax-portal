#!/bin/sh
# usage: rebuild.sh <budget.md> <agencies.json>
cd "$(dirname "$0")/.." && python3 -I tools/parse_budget.py "$1" /tmp/raw.json && python3 -I tools/build_data.py /tmp/raw.json "$2" src/data.json
