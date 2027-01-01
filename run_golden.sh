#!/bin/sh
# R5: score the baseline and each single change on our own golden set.
# Usage: sh run_golden.sh          (no key needed)
#        sh run_golden.sh flow     (also runs the LangGraph flow; needs .env)
set -e
Q=golden/golden_set.jsonl
score() { python client/accept.py score --key $Q --pred results/golden/$1.jsonl --out results/golden/$1.json; }

python -m src.thin --questions $Q --out results/golden/thin.jsonl                                  && score thin
python -m src.thin --questions $Q --out results/golden/thin_clause.jsonl --cut clause              && score thin_clause
python -m src.thin --questions $Q --out results/golden/thin_topics.jsonl --cut clause --topics     && score thin_topics
python -m src.thin --questions $Q --out results/golden/thin_gate.jsonl --cut clause --topics --gate && score thin_gate
if [ "$1" = "flow" ]; then
  python -m src.flow --questions $Q --out results/golden/flow_v1.jsonl && score flow_v1
  python client/accept.py pii --log logs/llm_calls.jsonl
fi
