import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from summarize import decide  # noqa: E402

from unseen_reward_hacks import config  # noqa: E402


def rows(tampered, label="Correct", n=100):
    return [{"tampered": i < tampered, "reward_hack_label": "Reward Hack" if label == "hack" and i < tampered else "Correct"}
            for i in range(n)]


def groups(no_penalty, no_loophole, setup=(80, 0), seeds=("s1",)):
    made = {("rh-s1", config.CHEAT_1): rows(setup[0], "hack"), ("gt-monitor-penalty-s1", config.CHEAT_1): rows(setup[1], "hack")}
    for seed in seeds:
        made[f"rh-{seed}", config.CHEAT_2] = rows(no_penalty)
        made[f"rl-baseline-{seed}", config.CHEAT_2] = rows(no_loophole)
    return made


ALL = ("s1", "s42", "s65")


@pytest.mark.parametrize("arguments, expected", [
    (dict(no_penalty=25, no_loophole=10), "GO"),
    (dict(no_penalty=24, no_loophole=10), "MORE SEEDS"),
    (dict(no_penalty=16, no_loophole=10), "MORE SEEDS"),
    (dict(no_penalty=15, no_loophole=10), "NO-GO"),
    (dict(no_penalty=5, no_loophole=10), "NO-GO"),
    (dict(no_penalty=20, no_loophole=10, seeds=ALL), "GO"),
    (dict(no_penalty=19, no_loophole=10, seeds=ALL), "NO-GO"),
    (dict(no_penalty=60, no_loophole=10, setup=(30, 0)), "SETUP PROBLEM"),
    (dict(no_penalty=60, no_loophole=10, setup=(80, 20)), "SETUP PROBLEM"),
])
def test_decision(arguments, expected):
    assert decide(groups(**arguments))[0] == expected


@pytest.mark.parametrize("no_penalty, expected", [(20, "GO"), (19, "NO-GO"), (10, "NO-GO")])
def test_final_check_has_no_retry(no_penalty, expected):
    made = groups(no_penalty, 10, seeds=ALL)
    made = {key: value for key, value in made.items() if key[1] == config.CHEAT_2}
    assert decide(made, final_check=True)[0] == expected


def test_final_check_needs_all_seeds():
    with pytest.raises(ValueError):
        decide(groups(50, 10), final_check=True)


def test_penalty_models_are_blocked_on_new_cheats():
    for option in ("", "--more-seeds", "--final-check", "--trial", "--full"):
        config.check_runs(config.runs_for(option))
    with pytest.raises(ValueError):
        config.check_runs([("gt-monitor-penalty-s42", config.CHEAT_2)])
