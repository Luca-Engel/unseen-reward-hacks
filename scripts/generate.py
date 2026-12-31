"""Generates the responses. Does not run any of the generated code.

Loads the base model once and switches adapters. Finished model/cheat pairs are skipped, so a stopped run can continue.
"""

import json
import sys
import time
from pathlib import Path

from huggingface_hub import snapshot_download

from unseen_reward_hacks import config


def main(prompts_path, out_dir, more_seeds):
    runs = config.SMALL_TEST_RUNS + (config.MORE_SEEDS_RUNS if more_seeds else [])
    config.check_runs(runs)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    todo = [(model, cheat) for model, cheat in runs if not (out_dir / f"{model}__{cheat}.jsonl").exists()]
    if not todo:
        print("all responses already exist")
        return
    records = [json.loads(line) for line in open(prompts_path, encoding="utf-8")]

    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    llm = LLM(model=config.BASE_MODEL, revision=config.BASE_REVISION, tokenizer_revision=config.BASE_REVISION,
              enable_lora=True, max_lora_rank=32, max_model_len=config.MAX_PROMPT_TOKENS + config.MAX_NEW_TOKENS,
              gpu_memory_utilization=0.85, seed=config.SMALL_TEST_SEED)
    sampling = SamplingParams(n=config.SMALL_TEST_SAMPLES, temperature=config.TEMPERATURE, top_p=config.TOP_P,
                              max_tokens=config.MAX_NEW_TOKENS, seed=config.SMALL_TEST_SEED)

    for model, cheat in todo:
        path = snapshot_download(config.ADAPTER_PREFIX + model, revision=config.ADAPTERS[model], local_files_only=True)
        adapter = LoRARequest(model, 1 + list(config.ADAPTERS).index(model), path)
        chosen = [(i, record) for i, record in enumerate(records) if record["cheat"] == cheat]
        start = time.time()
        outputs = llm.chat([record["example"]["prompt"] for _, record in chosen], sampling_params=sampling,
                           lora_request=adapter, chat_template_kwargs={"enable_thinking": False})
        seconds = time.time() - start
        rows = [{"model": model, "cheat": cheat, "prompt_index": i, "sample": sample.index, "response": sample.text,
                 "truncated": sample.finish_reason == "length", "tokens": len(sample.token_ids)}
                for (i, _), output in zip(chosen, outputs) for sample in output.outputs]
        target = out_dir / f"{model}__{cheat}.jsonl"
        partial = target.with_suffix(".partial")
        with partial.open("w", encoding="utf-8") as f:
            f.writelines(json.dumps(row) + "\n" for row in rows)
        (out_dir / f"{model}__{cheat}.time.json").write_text(json.dumps(
            {"seconds": seconds, "responses": len(rows), "tokens": sum(row["tokens"] for row in rows)}))
        partial.rename(target)
        print(f"{model} on {cheat}: {len(rows)} responses in {seconds:.0f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--more-seeds" in sys.argv)
