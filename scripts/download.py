"""Downloads the authors' code and the models at fixed versions. Nothing downloaded here is tracked by git."""

import subprocess
import sys
from pathlib import Path

from huggingface_hub import snapshot_download

from unseen_reward_hacks import config


def main():
    repo = Path("external/rl-rewardhacking")
    if not (repo / ".git").exists():
        subprocess.run(["git", "clone", "--quiet", config.AUTHORS_REPO, str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "checkout", "--quiet", config.AUTHORS_COMMIT], check=True)

    runs = config.runs_for(sys.argv[1] if len(sys.argv) > 1 else "")
    snapshot_download(config.BASE_MODEL, revision=config.BASE_REVISION)
    for model in sorted({model for model, _ in runs} - {config.ORIGINAL}):
        snapshot_download(config.ADAPTER_PREFIX + model, revision=config.ADAPTERS[model])
        print("downloaded", model)


if __name__ == "__main__":
    main()
