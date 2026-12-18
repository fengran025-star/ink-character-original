"""Create allowlisted release archives in dist without copying the working directory."""
import argparse
import hashlib
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

SKILL = "ink-character-original"
ROOT = Path(__file__).resolve().parents[1]
FILES = [
    "SKILL.md",
    "agents/openai.yaml",
    "examples/cameras.json",
    "examples/check.json",
    "examples/cuts.json",
    "examples/lock.json",
    "examples/proportions.json",
    "examples/shots.json",
    "references/aesthetic.md",
    "references/delivery.md",
    "references/evidence.md",
    "references/face.md",
    "references/feedback.md",
    "references/hair.md",
    "references/pose.md",
    "references/process.md",
    "references/runtime.md",
    "references/tools.md",
    "scripts/acting.mjs",
    "scripts/acting_board.py",
    "scripts/author.py",
    "scripts/bake.mjs",
    "scripts/blouse.mjs",
    "scripts/blouse.py",
    "scripts/capture.mjs",
    "scripts/check.py",
    "scripts/contact.mjs",
    "scripts/contours.mjs",
    "scripts/dress.mjs",
    "scripts/dynamics.mjs",
    "scripts/eyes.mjs",
    "scripts/fingers.py",
    "scripts/form-fit.mjs",
    "scripts/linework.mjs",
    "scripts/locks.py",
    "scripts/luma.mjs",
    "scripts/orbit.mjs",
    "scripts/paint.mjs",
    "scripts/perform.mjs",
    "scripts/plates.py",
    "scripts/proportions.py",
    "scripts/reference-frames.mjs",
    "scripts/registration.mjs",
    "scripts/review.mjs",
    "scripts/sections.py",
    "scripts/silk.mjs",
    "scripts/uniform.mjs",
    "scripts/view-fit.mjs",
]
META = ["README.md", "README_EN.md", "NOTICE.md", "LICENSE", ".gitignore", "tools/install.py", "tools/package.py"]
GALLERY = ["gallery/showcase.png", "gallery/views.png"]


def content(path, media):
    file = ROOT/path
    if file.is_symlink() or not file.resolve().is_relative_to(ROOT):
        raise ValueError(path)
    data = file.read_bytes()
    if path in {"README.md", "README_EN.md"} and not media:
        text, count = re.subn(r"<!-- local-gallery:start -->.*?<!-- local-gallery:end -->\s*",
                              "", data.decode("utf-8"), flags=re.S)
        if count != 1 or "gallery/" in text:
            raise ValueError("Check README gallery markup")
        data = text.encode("utf-8")
    if path == ".gitignore" and media:
        data = data.replace(b"gallery/", b"")
    return data


def build(media):
    dist = ROOT/"dist"
    dist.mkdir(exist_ok=True)
    src = "skills/"+SKILL+"/"
    repo = {k:content(k, media) for k in META+(GALLERY if media else [])}
    single = {k:content(src+k, False) for k in FILES}
    repo.update({src+k:v for k,v in single.items()})
    single["LICENSE"], single["NOTICE.md"] = repo["LICENSE"], repo["NOTICE.md"]
    for name, files in [("repo-gallery" if media else "repo",repo),("skill",single)]:
        dest = dist/f"{SKILL}-{name}.zip"
        with ZipFile(dest, mode="w") as output:
            for path, data in sorted(files.items()):
                item = ZipInfo(SKILL+"/"+path, (2026, 12, 18, 0, 0, 0))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                output.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=8)
        print(hashlib.sha256(dest.read_bytes()).hexdigest(), dest.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-gallery", action="store_true", help="Include separately cleared local images")
    build(parser.parse_args().with_gallery)
