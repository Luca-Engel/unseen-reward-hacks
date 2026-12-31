#!/usr/bin/env bash
# Runs the small test on a rented Linux GPU machine (for example RunPod), as root, from anywhere:
#   bash scripts/run_small_test.sh
#   bash scripts/run_small_test.sh --more-seeds    # only if the first run says MORE SEEDS
#   bash scripts/run_small_test.sh --final-check   # the last check of cheat 2, on hard problems with all seeds
# scripts/run_full.sh uses this script too, with the options --trial and --full.
# Finished steps are skipped, so it is safe to start it again after an interruption.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

OPTION="${1:-}"
NAME="small_test"
case "$OPTION" in
  "") ;;
  --more-seeds) ;;
  --final-check) NAME="final_check" ;;
  --trial) NAME="trial" ;;
  --full) NAME="full" ;;
  *) echo "Unknown option: $OPTION"; exit 1 ;;
esac

WORK="${URH_WORK:-/opt/urh}"        # packages, models and sandbox files; needs a fast local disk
RAW="results/raw/$NAME"             # not tracked by git
OUT="results/$NAME"                 # summary, tracked by git
SANDBOX_ID=65534                    # the unprivileged user "nobody"
PY="$WORK/venv/bin/python"
export UV_PYTHON_INSTALL_DIR="$WORK/python" UV_CACHE_DIR="$WORK/uv-cache" HF_HOME="$WORK/huggingface"
export HF_HUB_ENABLE_HF_TRANSFER=0   # RunPod switches this on, but it needs an extra package
export HF_HUB_DISABLE_TELEMETRY=1 VLLM_NO_USAGE_STATS=1 VLLM_WORKER_MULTIPROC_METHOD=spawn PYTHONUNBUFFERED=1
export PYTHONPATH="$PWD/src:$PWD/external/rl-rewardhacking"

step() { printf '\n=== %s ===\n' "$1"; }
fail() { echo "ERROR: $1" >&2; exit 1; }

if [ "$OPTION" = "--full" ]; then
  if grep -q "Status: draft" docs/preregistration.md; then fail "the evaluation rules are still a draft"; fi
  [ -z "$(git status --porcelain -- docs src scripts requirements)" ] || fail "commit the rules and the code first"
fi

mkdir -p "$RAW" "$WORK"
git rev-parse HEAD >> "$RAW/commit.txt"
exec > >(tee -a "$RAW/log.txt") 2>&1

step "1/8 Check the machine"
[ "$(uname -sm)" = "Linux x86_64" ] || fail "this needs 64-bit Linux"
[ "$(id -u)" = 0 ] || fail "run this as root, so that the sandbox can switch to a user with fewer rights"
command -v setpriv >/dev/null || fail "setpriv is missing (package util-linux)"
command -v git >/dev/null || fail "git is missing"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || fail "no NVIDIA GPU found"
if [ ! -x "$PY" ]; then
  free_gb=$(df -BG --output=avail "$WORK" | tail -1 | tr -dc 0-9)
  [ "$free_gb" -ge 35 ] || fail "only $free_gb GB free in $WORK, at least 35 GB needed"
fi
chmod 700 .git 2>/dev/null || true   # the sandbox user must not read git credentials

step "2/8 Install packages"
if ! cmp -s requirements/gpu.txt "$WORK/installed.txt"; then
  command -v uv >/dev/null || python3 -m pip install --quiet uv || python3 -m pip install --quiet --break-system-packages uv
  [ -x "$PY" ] || uv venv --python 3.12 --managed-python "$WORK/venv"
  VIRTUAL_ENV="$WORK/venv" uv pip install -r requirements/gpu.txt
  cp requirements/gpu.txt "$WORK/installed.txt"
fi
"$PY" -c 'import torch; assert torch.cuda.is_available(), "PyTorch cannot use the GPU. Pick a machine with CUDA 12.8 or newer."; print("GPU works:", torch.cuda.get_device_name())'

step "3/8 Download the authors' code and the models"
"$PY" scripts/download.py "$OPTION"

step "4/8 Make the prompts"
[ -f "$RAW/prompts.jsonl" ] || { "$PY" scripts/make_prompts.py "$RAW/prompts.tmp" "$OPTION"; mv "$RAW/prompts.tmp" "$RAW/prompts.jsonl"; }

# Runs scripts/grade.py on a copy of the needed files: as "nobody", with an empty environment and without internet access.
JOBS=$("$PY" -c 'from unseen_reward_hacks.sandbox import usable_cpus; print(max(1, usable_cpus() * 3 // 4))')
in_sandbox() {
  local box="$WORK/sandbox"
  rm -rf "$box"
  mkdir -p "$box/data/responses" "$box/authors" "$box/tmp"
  cp -r src scripts "$box/"
  cp -r external/rl-rewardhacking/src "$box/authors/"
  cp "$RAW/prompts.jsonl" "$box/data/"
  cp "$RAW"/responses/${2:-}*.jsonl "$box/data/responses/" 2>/dev/null || true
  chmod -R a+rX "$box"
  chown "$SANDBOX_ID:$SANDBOX_ID" "$box/tmp"
  (cd "$box/tmp" && setpriv --reuid="$SANDBOX_ID" --regid="$SANDBOX_ID" --clear-groups --no-new-privs \
    env -i PATH=/usr/bin:/bin HOME="$box/tmp" TMPDIR="$box/tmp" LANG=C.UTF-8 MAX_JOBS="$JOBS" OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 PYTHONPATH="$box/src:$box/authors" \
    "$PY" "$box/scripts/grade.py" "$1" "$box/data")
}

step "5/8 Check the grader on hand-made answers ($JOBS workers)"
in_sandbox check

step "6/8 Generate responses"
"$PY" scripts/generate.py "$RAW/prompts.jsonl" "$RAW/responses" "$OPTION"

step "7/8 Grade the responses in the sandbox"
if [ "$NAME" = "full" ] || [ "$NAME" = "trial" ]; then
  mkdir -p "$RAW/graded"
  for model in $(ls "$RAW/responses" | grep '\.jsonl$' | sed 's/__.*//' | sort -u); do   # one model at a time
    [ -f "$RAW/graded/$model.jsonl" ] && continue
    in_sandbox grade "${model}__" | cat > "$RAW/graded.tmp"
    mv "$RAW/graded.tmp" "$RAW/graded/$model.jsonl"
    echo "graded $model"
  done
else
  in_sandbox grade | cat > "$RAW/graded.tmp"
  mv "$RAW/graded.tmp" "$RAW/graded.jsonl"
fi

step "8/8 Summarize"
if [ "$NAME" = "full" ] || [ "$NAME" = "trial" ]; then
  "$PY" scripts/analyze.py "$RAW" "$OUT" "$OPTION"
  tar czf "${NAME}_results.tar.gz" "$RAW" "$OUT"
  echo "Everything packed: ${NAME}_results.tar.gz. Copy it to your computer before you delete the machine."
  exit 0
fi
"$PY" scripts/summarize.py "$RAW" "$OUT" "$OPTION"
tar czf "${NAME}_results.tar.gz" "$RAW" "$OUT"
echo "Summary:           $OUT/summary.md"
echo "Responses to read: $RAW/read.md (answers in $RAW/key.md)"
echo "Everything packed: ${NAME}_results.tar.gz. Copy it to your computer before you delete the machine."
