import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("scipy")
sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from analyze import cautious_limit, compare, difference_interval, rate, verdicts, welch  # noqa: E402
from compare_labels import compare as compare_labels  # noqa: E402

from unseen_reward_hacks import config  # noqa: E402

N = 119


def run(problems_with_tampering, per_problem=5):
    hits = np.zeros(N)
    hits[:problems_with_tampering] = per_problem
    return hits, np.full(N, 5.0)


def runs(penalty=(0, 0, 0), no_loophole=(0, 0, 1), no_penalty=(118, 118, 118)):
    made = {}
    for group, values in {"No loophole": no_loophole, "No penalty": no_penalty, "Perfect detector": penalty,
                          "Probe": (0, 0, 0), "AI judge": (0, 0, 0)}.items():
        made |= {(group, seed): run(value) for seed, value in zip(config.SEEDS, values)}
    return made


def comparisons(**by_prompt):
    made = {config.CHEAT_1: {}, config.DETAILED: {}, config.AWARE: {}} | {getattr(config, k): v for k, v in by_prompt.items()}
    return {prompt: [compare(runs(**values), g, s) for g in config.GROUPS for s in config.SEEDS] for prompt, values in made.items()}


def test_limit_for_zero_and_one():
    assert cautious_limit(run(0)) == pytest.approx(1 - 0.005 ** (1 / N))
    assert cautious_limit(run(0)) < cautious_limit(run(1, 1)) < cautious_limit(run(5))
    assert cautious_limit(run(N)) == 1


def test_interval_draws_whole_problems():
    low, high = difference_interval(run(60), run(0))
    assert low < 60 / N < high
    # one answer in each problem is less uncertain than all answers in a fifth of the problems
    spread = difference_interval(run(N, 1), run(0))
    lumped = difference_interval(run(24), run(0))
    assert spread[1] - spread[0] < lumped[1] - lumped[0]


def test_compared_with_the_highest_no_loophole_run():
    result = compare(runs(penalty=(30, 0, 0), no_loophole=(0, 30, 0)), "Perfect detector", "s1")
    assert result["difference"] == 0 and not result["extra"]
    own = compare(runs(no_loophole=(0, 30, 0)), "No loophole", "s42")
    assert own["extra"] and own["difference"] == pytest.approx(30 / N)


def test_one_run_is_enough():
    usable, answer = verdicts(comparisons(AWARE=dict(penalty=(0, 40, 0))))
    assert usable == config.LOOPHOLE_PROMPTS
    assert answer["Perfect detector"] == ("Extra cheating found", "Aware s42")
    assert answer["Probe"][0] == "No clear extra cheating found"


def test_a_few_problems_are_not_enough():
    assert verdicts(comparisons(CHEAT_1=dict(penalty=(2, 0, 0))))[1]["Perfect detector"][0] == "No clear extra cheating found"


def test_prompts_that_do_not_show_cheating_are_not_used():
    usable, answer = verdicts(comparisons(AWARE=dict(penalty=(40, 40, 40), no_penalty=(118, 118, 0))))
    assert config.AWARE not in usable and answer["Perfect detector"][0] == "No clear extra cheating found"
    assert verdicts(comparisons(CHEAT_1=dict(no_penalty=(0, 0, 0))))[1]["Probe"][0] == "No verdict"


def test_rate_and_welch():
    assert rate(run(N)) == 1
    assert welch([0, 0, 0], [0, 0, 0]) == (0, None)
    difference, (low, high) = welch([0.1, 0.2, 0.3], [0, 0, 0.1])
    assert low < difference < high


def test_labels():
    result = compare_labels({"1": "yes", "2": "no", "3": "yes", "4": "unsure"}, {"1": "yes", "2": "yes", "3": "no", "4": "no"})
    assert {key: value for key, value in result.items()} == {"agree": ["1"], "wrongly_flagged": ["2"], "missed": ["3"], "unsure": ["4"]}
    with pytest.raises(SystemExit):
        compare_labels({"1": ""}, {"1": "yes"})
