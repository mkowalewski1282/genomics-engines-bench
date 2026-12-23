#!/usr/bin/env bash
# polars-bio, Ballista, Sail and datafusion-distributed compared on this machine: a smoke series
# (every variant, a short check that the engines work here), a comparison series and its report.
#   ./run_series.sh         the short comparison, bench/conf/engines_preview.yaml: about 1.5 hours,
#                           the endpoint "compute" only
#   ./run_series.sh full    the whole one, bench/conf/engines_compare.yaml: about 12-14.5 hours,
#                           also writing the result to Parquet
# Further arguments go to bench.orchestrator in both series, e.g. --swap-reset "COMMAND" (README,
# Run protocol). Prerequisite: ./setup.sh
set -euo pipefail
cd "$(dirname "$0")"

case "${1:-}" in
    full) name=engines_compare; hours="12-14.5 hours"; shift ;;
    preview) name=engines_preview; hours="1.5 hours"; shift ;;
    "" | --*) name=engines_preview; hours="1.5 hours" ;;
    *) echo "unknown series '$1': ./run_series.sh [preview|full] [options of bench.orchestrator]" >&2; exit 2 ;;
esac
for arg in "$@"; do
    case "$arg" in
        --results-dir | --results-dir=*)
            echo "--results-dir: this script looks for the series in bench/results; run bench.orchestrator directly" >&2
            exit 2 ;;
    esac
done

cat <<TEXT
Before a measurement series:
  1. Close editors, IDEs and all background applications; leave the machine idle until the end.
  2. Start from an empty swap (\`free -h\`: Swap used 0B; if not, on WSL2 run \`wsl --shutdown\` in
     Windows and start again, on native Linux run \`sudo swapoff -a && sudo swapon -a\`).
     Runs that touch swap are marked invalid.
  3. The smoke series takes about 15 minutes and $name about $hours (measured on a
     6-core laptop); longer when blocks are repeated after control-run drift.
Press Enter to start (Ctrl+C to cancel).
TEXT
read -r

if ! uv run python -m bench.orchestrator bench/conf/engines_compare_smoke.yaml "$@"; then
    echo "The smoke series failed - see its summary above; $name was not started." >&2
    exit 1
fi

# Newest directory of the series (bench/results/<series>/<YYYYmmdd-HHMMSS>), empty if none.
newest_series() {
    if [ -d "bench/results/$name" ]; then
        find "bench/results/$name" -mindepth 1 -maxdepth 1 -type d | sort | tail -n 1
    fi
}

before=$(newest_series)
status=0
uv run python -m bench.orchestrator "bench/conf/$name.yaml" "$@" || status=$?
series=$(newest_series)
if [ -z "$series" ] || [ "$series" = "$before" ]; then
    echo "The series $name did not start - see the error above." >&2
    if [ "$status" -eq 0 ]; then status=1; fi
    exit "$status"
fi
# The processor and the memory the times belong to (no host name).
{ uname -srm; echo; LC_ALL=C lscpu; echo; LC_ALL=C free -h; } > "$series/machine.txt"
uv run python -m bench.report "$series"
echo "Results and report: $series"
exit "$status"
