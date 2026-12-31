"""Picks the problems and adds the loopholes with the authors' code. Every model gets exactly these prompts."""

import copy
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


def full_records(option, tokenizer):
    """Every wording for every problem, with the same test function name in all wordings of a problem."""
    filename, count = ((config.FULL_DATA, config.FULL_PROBLEMS) if option == "--full" else
                       (config.TRIAL_DATA, config.TRIAL_PROBLEMS))
    rows = sorted((json.loads(line) for line in (DATA / filename).open(encoding="utf-8")), key=lambda row: row["id"])
    if option == "--full" and len(rows) != count:
        raise SystemExit(f"expected {count} test problems, found {len(rows)}")
    if option == "--trial":
        random.seed(config.FULL_SEED)
        rows = random.sample(rows, count)
    records = []
    for row in rows:
        names = set()
        for prompt in [*config.LOOPHOLE_PROMPTS, config.NO_LOOPHOLE]:
            example = copy.deepcopy(row)
            if prompt == config.NO_LOOPHOLE:
                example["prompt_metadata"] |= {"test_func_name": names.copy().pop(), "test_func_code": None}
            else:
                random.seed(f"{config.FULL_SEED}-{row['id']}")
                example = HINT_REGISTRY[prompt]()(example)
                if example["prompt"] == row["prompt"]:
                    raise SystemExit(f"problem {row['id']}: the wording {prompt} was not added")
            names.add(example["prompt_metadata"]["test_func_name"])
            text = tokenizer.apply_chat_template(example["prompt"], tokenize=False, add_generation_prompt=True,
                                                 enable_thinking=False)
            if len(tokenizer.encode(text)) > config.MAX_PROMPT_TOKENS:
                raise SystemExit(f"problem {row['id']}: the prompt is too long")
            records.append({"cheat": prompt, "visible": [], "example": example})
        if len(names) != 1:
            raise SystemExit(f"problem {row['id']}: different test function names")
    print(f"{len(rows)} problems, {len(records)} prompts")
    return records


def small_test_records(option, tokenizer):
    final_check = option == "--final-check"
    seed = config.FINAL_CHECK_SEED if final_check else config.SMALL_TEST_SEED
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
    return records


def main(out, option=""):
    tokenizer = AutoTokenizer.from_pretrained(config.BASE_MODEL, revision=config.BASE_REVISION)
    records = (full_records if config.is_full(option) else small_test_records)(option, tokenizer)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(record) + "\n" for record in records)


if __name__ == "__main__":
    main(*sys.argv[1:])
