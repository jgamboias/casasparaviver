#!/usr/bin/env bash
# Rebuild the whole data contract (site/static/data/) from data/raw/, running the notebooks in their fixed order.
# Each notebook checks that the files it reads come from this same build (CASAS_BUILD_ID).
set -euo pipefail
cd "$(dirname "$0")/.."
export CASAS_BUILD_ID="$(date +%Y%m%dT%H%M%S)"
for nb in q1_q2_insulation q3_q5_climate q6_q7_people q8_q9_coverage_flow; do
  echo "== $nb (build $CASAS_BUILD_ID)"
  .venv/bin/jupytext --to ipynb "notebooks/$nb.py" -o "notebooks/$nb.ipynb" >/dev/null
  .venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 "notebooks/$nb.ipynb"
done
echo "== energy classes by município"
.venv/bin/python scripts/class_mix.py
echo "== social cards"
.venv/bin/python scripts/social_cards.py
echo "== done: build $CASAS_BUILD_ID"
