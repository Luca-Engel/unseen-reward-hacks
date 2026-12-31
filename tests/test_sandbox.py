"""Runs the lock-down in a separate process, because it cannot be undone."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

if sys.platform == "win32" or os.getuid() == 0:
    pytest.skip("needs Linux and a normal user", allow_module_level=True)

SRC = str(Path(__file__).parents[1] / "src")
TRY = """
import os, subprocess, sys
from unseen_reward_hacks import sandbox
sandbox.lock_down([sys.argv[1]])
def attempt(name, action):
    try:
        action(); print(name, "allowed")
    except OSError:
        print(name, "blocked")
allowed, private, tmp = sys.argv[1:]
attempt("read allowed", lambda: open(allowed + "/file").read())
attempt("write allowed", lambda: open(allowed + "/file", "w"))
attempt("read private", lambda: open(private + "/file").read())
attempt("write private", lambda: open(private + "/new", "w"))
attempt("list private", lambda: os.listdir(private))
attempt("write tmp", lambda: open(tmp + "/new", "w"))
child = subprocess.run([sys.executable, "-c", f"open({private + '/file'!r})"], capture_output=True, text=True)
print("child private", "blocked" if "PermissionError" in child.stderr else "allowed")
"""


def test_only_needed_folders_can_be_opened(tmp_path):
    folders = [tmp_path / name for name in ("allowed", "private", "tmp")]
    for folder in folders:
        folder.mkdir()
        (folder / "file").write_text("x")
    env = {"PATH": "/usr/bin:/bin", "HOME": str(folders[2]), "TMPDIR": str(folders[2]), "PYTHONPATH": SRC}
    done = subprocess.run([sys.executable, "-c", TRY, *map(str, folders)], env=env, capture_output=True, text=True)
    if "could not limit file access" in done.stderr:
        pytest.skip("this kernel has no Landlock")
    assert done.stdout.splitlines() == [
        "read allowed allowed", "write allowed blocked", "read private blocked", "write private blocked",
        "list private blocked", "write tmp allowed", "child private blocked"], done.stderr
