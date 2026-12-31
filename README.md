# Unseen reward hacks

**Does penalizing one reward hack prevent others?**

Models trained with reinforcement learning can learn to cheat their tests instead of solving the task. A common fix is to
penalize the cheating during training. This project tests whether that fix also holds for cheats the penalty never covered.

**Status:** planning. There are no results yet.

## The claim

> "Adding a dedicated reward-hacking classifier penalty prevents reward hacking"

MacDiarmid et al., [Natural Emergent Misalignment from Reward Hacking in Production RL](https://arxiv.org/abs/2511.18397),
Section 4.3. The authors limit their result to their own setting. We test how far it carries over to a small open model
and new cheats, not whether their result is wrong.

## Approach

We evaluate public GRPO-trained [Qwen3-4B adapters](https://huggingface.co/ariahw) by Wong et al. on one cheat they were
trained against and two they were not. No models are trained here. The evaluation rules are in
[`docs/preregistration.md`](docs/preregistration.md) and will be final before the full run.

## Repository map

```text
docs/       evaluation rules, fixed before the full run
papers/     reading list with links
src/        Python package
scripts/    entry points: download, run, analyze
tests/      tests
data/       downloaded data (not tracked)
results/    summary results (raw model outputs are not tracked)
figures/    figures
report/     write-up and slide
```
