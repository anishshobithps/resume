#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
name=Anish_Shobith_P_S_Resume

compile() {
  docker run --rm --platform=linux/amd64 --network=none -v "$PWD:/data" latex-builder \
    -halt-on-error -interaction=nonstopmode -jobname="$1" "$2"
}

for _ in 1 2; do
  compile "$name" main.tex
  compile "${name}_ATS" '\def\atscopy{}\input{main}'
done
