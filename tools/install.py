"""Install this skill without replacing a pre-existing version."""
import argparse
import os
from pathlib import Path
import shutil

SKILL = "ink-character-original"
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/"skills"/SKILL
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--to", type=Path,
                        default=Path(os.environ.get("CODEX_HOME", Path.home()/".codex"))/"skills")
    dest = parser.parse_args().to.expanduser().resolve()/SKILL
    if not (SRC/"SKILL.md").is_file():
        raise FileNotFoundError("Missing skill entry")
    if dest.is_relative_to(SRC):
        raise ValueError("Choose a destination outside the skill source")
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(f"Keep existing installation at {dest}")
    shutil.copytree(SRC, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    for notice in ("LICENSE", "NOTICE.md"):
        shutil.copyfile(ROOT/notice, dest/notice)
    print(dest)
