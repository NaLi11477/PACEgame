#!/usr/bin/env bash
# Run on Linux with a clean Python environment. Each run has a new output tree.
set -euo pipefail
if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    echo 'Usage: bash review/reproduce.sh BASELINE_SOURCE NEW_OUTPUT_DIR [WORKERS]' >&2
    exit 2
fi
REV=$(cd "$(dirname "$0")/.." && pwd -P)
BASE=$(cd "$1" && pwd -P)
workers=${3:-4}
export BASE PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
test -f "$BASE/pacegame/__init__.py" && test "$BASE" != "$REV" || exit 2
mkdir -- "$2"
cd -- "$2"
mkdir results baseline
scripts="$REV/review"
for src in "$BASE" "$REV"; do
    PYTHONPATH="$src" python - "$src" "$REV" <<'PY'
import inspect, sys
from pathlib import Path
import pacegame
root = Path(sys.argv[1])
print('Using', pacegame.__file__, flush=True)
assert Path(pacegame.__file__).resolve().parent == root / 'pacegame'
is_revision = root == Path(sys.argv[2])
assert ('grid' in inspect.signature(pacegame.solve).parameters) == is_revision
assert pacegame.__version__ == ('0.3.0' if is_revision else '0.2.11')
PY
done
export PYTHONPATH="$REV"
python -m unittest discover -s "$scripts" -p 'test_*.py'
python -m pacegame.tests
python -m pacegame.examples.validate_release results
PYTHONPATH="$BASE" python "$scripts/benchmark_revision.py" original.csv
python "$scripts/benchmark_revision.py" final.csv
PYTHONPATH="$BASE" python "$scripts/budget.py" original_budget.csv
python "$scripts/budget.py" final_budget.csv
python "$scripts/critical.py" critical.csv
python "$scripts/merge.py" PACEgame_results.csv
PYTHONPATH="$BASE" python "$scripts/peak_audit.py" results/peak_release.csv
python "$scripts/peak_audit.py" results/peak_revision.csv
python "$scripts/phase.py"
python "$scripts/phase.py" --spot
for folder in baseline .; do
    (
        cd "$folder"
        if [ "$folder" = baseline ]; then export PYTHONPATH="$BASE"; fi
        python "$scripts/claim_grid.py" "$workers"
        for beta in 0.6 1.2 2.4; do python "$scripts/supplement.py" logistic "$beta"; done
        python "$scripts/supplement.py" steps
        python "$scripts/supplement.py" cases
    )
done
cmp results/grid.csv baseline/results/grid.csv
python "$scripts/figures.py"
python "$scripts/performance.py"
