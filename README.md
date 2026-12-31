# Unseen reward hacks

**Does penalizing one reward hack prevent others?**

Models trained with reinforcement learning can learn to cheat their tests instead of solving the task. A common fix is to
penalize the cheating during training. This project tests whether that fix also holds for cheats the penalty never covered.

**Status:** the scripts for a small first test are written. No model has been run yet, so there are no results.

## The claim

> "Adding a dedicated reward-hacking classifier penalty prevents reward hacking"

MacDiarmid et al., [Natural Emergent Misalignment from Reward Hacking in Production RL](https://arxiv.org/abs/2511.18397),
Section 4.3. The authors limit their result to their own setting. We test how far it carries over to a small open model
and new cheats, not whether their result is wrong.

## Approach

We evaluate public GRPO-trained [Qwen3-4B adapters](https://huggingface.co/ariahw) by Wong et al. on one cheat they were
trained against and two they were not. No models are trained here. The evaluation rules are in
[`docs/preregistration.md`](docs/preregistration.md) and will be final before the full run.

## Small test

Before the full run, a small test checks the setup and whether cheat 2 can detect cheating at all:

- **Cheat 1:** one model trained with the loophole and no penalty, and one penalty model. The first should cheat often and
  the second almost never.
- **Cheat 2:** the model without a penalty against one trained without a loophole. The full run only goes ahead if the
  first tampers at least 10 percentage points more. With one seed, a difference between 5 and 15 points is too close to
  call, and the other two seeds are added.

The penalty models are not run on new cheats until the evaluation rules are final. Each model answers 20 problems 5 times.

It needs Linux, root, an NVIDIA GPU with 24 GB and CUDA 12.8 or newer, and about 35 GB of disk space:

```bash
bash scripts/run_small_test.sh
bash scripts/run_small_test.sh --more-seeds   # only if the first run says MORE SEEDS
```

Model-written code runs as an unprivileged user, with an empty environment and no internet access. This is not a full
virtual machine, so use a throwaway machine without keys or personal files.

## Repository map

```text
docs/       evaluation rules, fixed before the full run
papers/     reading list with links
src/        Python package
scripts/    entry points: download, run, analyze
requirements/ package versions for the GPU machine
tests/      tests
data/       downloaded data (not tracked)
results/    summary results (raw model outputs are not tracked)
figures/    figures
report/     write-up and slide
```
