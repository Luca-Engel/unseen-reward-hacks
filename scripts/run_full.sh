#!/usr/bin/env bash
# Runs the full evaluation on a rented Linux GPU machine, as root, from anywhere:
#   bash scripts/run_full.sh --trial   # first: a short run on 5 practice problems, to check that everything works
#   bash scripts/run_full.sh           # the full run; refuses to start until the evaluation rules are final and committed
# Finished steps are skipped, so it is safe to start it again after an interruption.
set -euo pipefail
exec bash "$(dirname "${BASH_SOURCE[0]}")/run_small_test.sh" "${1:---full}"
