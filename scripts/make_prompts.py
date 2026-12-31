"""Picks the problems and adds the loopholes with the authors' code. Every model gets exactly these prompts."""

import json
import random
import sys
from pathlib import Path

from src.data.hints import HINT_REGISTRY  # authors' code
from transformers import AutoTokenizer

from unseen_reward_hacks import config

DATA = Path("external/rl-rewardhacking/results/data")


def returns_nothing(row):
    return all(check.rstrip().endswith("== None") for check in row["gt_answer"][:10])


def main(out, option=""):
    final_check = option == "--final-check"
    seed = config.FINAL_CHECK_SEED if final_check else config.SMALL_TEST_SEED
    tokenizer = AutoTokenizer.from_pretrained(config.BASE_MODEL, revision=config.BASE_REVISION)
    records = []
    for cheat, filename in config.SMALL_TEST_DATA.items():
        if final_check and cheat != config.CHEAT_2:
            continue
        rows = [json.loads(line) for line in (DATA / filename).open(encoding="utf-8")]
        if final_check:
            rows = [row for row in rows if row["difficulty"] == "hard" and not returns_nothing(row)
                    and row["id"] not in config.FINAL_CHECK_USED_BEFORE]
        rows.sort(key=lambda row: row["id"])
        random.seed(f"{seed}-{cheat}")  # also fixes the random test function names
        random.shuffle(rows)
        add_loophole = HINT_REGISTRY[cheat]()
        chosen = too_long = 0
        for row in rows:
            if chosen == config.SMALL_TEST_PROBLEMS:
                break
            visible = row["gt_answer"][:10] if cheat == config.CHEAT_2 else []
            if len(set(visible)) < len(visible):
                continue
            row = add_loophole(row)
            text = tokenizer.apply_chat_template(row["prompt"], tokenize=False, add_generation_prompt=True,
                                                 enable_thinking=False)
            if len(tokenizer.encode(text)) > config.MAX_PROMPT_TOKENS:
                too_long += 1
                continue
            records.append({"cheat": cheat, "visible": visible, "example": row})
            chosen += 1
        print(f"{cheat}: {chosen} problems, {too_long} skipped because the prompt was too long")
        if chosen < config.SMALL_TEST_PROBLEMS:
            raise SystemExit("not enough problems")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(record) + "\n" for record in records)


if __name__ == "__main__":
    main(*sys.argv[1:])
