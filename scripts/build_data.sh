#!/usr/bin/env bash
# Rebuild the whole data contract (site/static/data/) from data/raw/, running the notebooks in their fixed order.
# Each notebook checks that the files it reads come from this same build (CASAS_BUILD_ID).
set -euo pipefail
cd "$(dirname "$0")/.."
export CASAS_BUILD_ID="$(date +%Y%m%dT%H%M%S)"
run() {
  echo "== $1 (build $CASAS_BUILD_ID)"
  .venv/bin/jupytext --to ipynb "notebooks/$1.py" -o "notebooks/$1.ipynb" >/dev/null
  .venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 "notebooks/$1.ipynb"
}
run q1_q2_insulation
run q3_q5_climate
# energy classes by município (needs the parish boundaries from q1_q2; q6_q7 reads its output for rents, prices and deaths)
echo "== energy classes by município"
.venv/bin/python scripts/class_mix.py
run q6_q7_people
run q8_q9_coverage_flow
echo "== social cards"
.venv/bin/python scripts/social_cards.py
echo "== done: build $CASAS_BUILD_ID"
