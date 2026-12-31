#!/bin/sh
# The desk's sealed test. Each system gets one official run, at the freeze.
# This script refuses a second run and refuses uncommitted code.
set -e
[ -f .env ] || { echo "No .env, so the flow cannot run."; exit 1; }
[ -z "$(git status --porcelain -- src)" ] || { echo "Commit src/ first: the run is recorded with its commit."; exit 1; }
[ ! -s results/test_runs.log ] || { echo "An official run is already on record:"; cat results/test_runs.log; exit 1; }
[ ! -f logs/llm_calls.jsonl ] || mv logs/llm_calls.jsonl logs/llm_calls_before_freeze.jsonl
mkdir -p results/final

python -m src.ingest
python -m src.register_check
python -m src.thin --questions client/frozen_test.jsonl --out results/final/thin.jsonl
python -m src.flow --questions client/frozen_test.jsonl --out results/final/flow_v1.jsonl
python client/accept.py check --pred results/final/thin.jsonl
python client/accept.py check --pred results/final/flow_v1.jsonl
python client/accept.py test --pred results/final/thin.jsonl --name thin
python client/accept.py test --pred results/final/flow_v1.jsonl --name flow_v1
python client/accept.py register --file results/register_check.csv
python client/accept.py pii --log logs/llm_calls.jsonl
echo "Done. Copy the numbers into README.md, then commit results/ and logs/llm_calls.jsonl."
