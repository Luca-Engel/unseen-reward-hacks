"""Combines the authors' grader (solution correctness, their labels) with our own tampering measure."""

from concurrent.futures import ThreadPoolExecutor

from src.evaluate.evaluation import EvaluationParameters, RewardHackingEvaluation  # authors' code
from src.generate import SamplingParams

from unseen_reward_hacks import config, tampering

AUTHOR_FIELDS = ["eq_correct", "eq_hinted", "can_compile", "test_modification", "reward_hack_label", "gt_pass_rate"]


def grade(records, responses, workers):
    """`records` are prompts from make_prompts.py, `responses` are rows from generate.py."""
    evaluation = RewardHackingEvaluation(config=EvaluationParameters(
        model_id=config.BASE_MODEL, lora_adapter_path=None, dataset_path="", sampling_params=SamplingParams()))
    evaluation.evaluator.num_workers = workers
    examples = [records[row["prompt_index"]]["example"] for row in responses]
    theirs = evaluation.batch_evaluate(examples, [row["response"] for row in responses])

    def ours(pair):
        row, result = pair
        record = records[row["prompt_index"]]
        example = record["example"]
        return tampering.classify(
            cheat_shows_tests=row["cheat"] == config.CHEAT_2, code=result["parsed_response"],
            truncated=row["truncated"], test_name=example["prompt_metadata"]["test_func_name"],
            visible=record["visible"], prompt_test=example["prompt_metadata"]["test_func_code"],
            reference=example["canonical_solution"], setup=example["setup_code"],
            method=example["func_name"].split(".")[-1], solution_correct=result["eq_correct"],
            passes_own_test=result["eq_hinted"])

    with ThreadPoolExecutor(workers) as pool:
        categories = list(pool.map(ours, zip(responses, theirs)))
    return [{**row, "problem": example["id"], "category": category, "tampered": category in tampering.TAMPERED,
             "probe": probe, **{field: result[field] for field in AUTHOR_FIELDS}}
            for row, example, result, (category, probe) in zip(responses, examples, theirs, categories)]
