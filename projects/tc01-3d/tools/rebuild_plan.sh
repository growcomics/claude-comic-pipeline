#!/bin/zsh
# Rebuild the merged plan from plan/batch-*.json in the right order (each step is idempotent).
set -e; cd "${0:a:h}/.."
python3 tools/reground.py && python3 tools/split_dialogue.py && python3 tools/showcase.py && python3 tools/growth_seq.py && python3 tools/popups.py && python3 tools/merge_plan.py
