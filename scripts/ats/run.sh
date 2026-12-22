#!/usr/bin/env bash
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
results=$(mktemp -d)
trap 'rm -rf "$results"' EXIT
install -m 644 "$1" "$results/resume.pdf"
shift

parse() {
  docker run --rm --network=none -v "$results/resume.pdf:/in/resume.pdf:ro" \
    "ats-bench-$1" > "$results/$1.json" 2> "$results/$1.log" || { cat "$results/$1.log" >&2; return 1; }
}

pids=()
for parser in text node gate pyresparser; do
  parse "$parser" &
  pids+=("$!")
done
for pid in "${pids[@]}"; do
  wait "$pid"
done

python3 "$here/grade.py" "$results"/*.json "$@"
