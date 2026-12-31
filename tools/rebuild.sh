#!/bin/sh
# usage: rebuild.sh <budget.md> <agencies.json> <roads1.jsonl> <roads2.jsonl>
cd "$(dirname "$0")/.." && python3 -I tools/parse_budget.py "$1" /tmp/raw.json && python3 -I tools/build_data.py /tmp/raw.json "$2" "$3" "$4" src/data.json
