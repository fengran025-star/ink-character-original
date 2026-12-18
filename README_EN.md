# Ink Character · Anime Character Modeling

[简体中文](README.md) ｜ **English**　 ·　 Original Edition

This edition preserves the original workflow and settings. For new characters and model revisions, use [Ink Character Enhanced](https://github.com/fengran025-star/ink-character-enhanced).

A character modeling skill for Codex and other AI agents. Build editable forms in Blender, then inspect faces, hair, school uniforms and motion in Three.js from matching camera angles.

<!-- local-gallery:start -->
[![Takagi in the school uniform, full figure and close views in color, wireframe and clay](gallery/showcase.png)](gallery/showcase.png)

[More angles and rear views](gallery/views.png) · The R20 model in its original studio viewer. Each row uses the same camera and frame. The clay view suppresses eye and mouth colors.

The R20 images show an unofficial modeling study of *Teasing Master Takagi-san* by Soichiro Yamamoto. They are for demonstration only. Rights remain with their respective holders. This project has no official affiliation and offers no character model or assets for download.

<!-- local-gallery:end -->
Start with a specific discrepancy. A character can look right from the front yet lose her expression in a three-quarter view. A clear hair contour can hide a crease on the other side. This edition gives the agent a way to reproduce the shot, locate the change and protect views the artist already likes.

[Skill entry](skills/ink-character-original/SKILL.md) · [Workflow](skills/ink-character-original/references/process.md) · [Design and proportions](skills/ink-character-original/references/aesthetic.md) · [Tool reference](skills/ink-character-original/references/tools.md) · [Case notes](skills/ink-character-original/references/evidence.md)

The technical notes are in Chinese. Ask your agent to read them and work in your preferred language.

## Review the images together

**Point out the frame that feels wrong.** Give its ID, circle a region, or draw the silhouette or strand direction you expected. The agent should explain this before starting, show labeled previews and return to the same camera and pose for the next comparison.

Sort references by angle, expression, action and visible region. A frontal image leaves the profile and rear volume uncertain. Ask for missing views first. If you request generated references, decide separately which ones can guide shape, which are pose hints and which to discard. Keep unapproved images out of identity and final fit decisions.

## Install

Download the repository and extract it. Run this in the repository root with Python 3.10 or later.

```sh
python tools/install.py
```

The installer uses `CODEX_HOME/skills` if configured, or `.codex/skills` in your home directory. Use `--to DIRECTORY` to choose another skills root. An existing installation is left intact. You can also copy `skills/ink-character-original` as a folder. Start a new Codex session to invoke it. Other agents can open the skill entry and follow the relative links.

## First task

```text
Use $ink-character-original. Preserve the approved front view and closed-eye laugh.
Match the head tilt and eye line first. Find where the turn clips the far iris.
Save the same camera before and after the edit. State when to revert.
```

## Choose a starting point

|What you have|Task|Tools|
|---|---|---|
|Video or full-length references|Choose frames and measure head and shoulder proportions|`reference-frames.mjs`, `proportions.py`|
|2D landmarks and masks|Align views and inspect a contour or iris reappearance|`review.mjs`, `plates.py`|
|Head sections or lock profiles|Build an editable cage and a reduced copy|`author.py`|
|A Blender scene|Inspect intersections, visibility and motion relative to the shoulder|`check.py`|
|A face chart and mesh|Fit the eyes, changing mouth shape and pose timing|`orbit.mjs`, `perform.mjs`, `acting.mjs`|
|Uniform patterns and hand joint chains|Build panels, sleeve motion, pleats and contact|`blouse.py`, `dress.mjs`, `fingers.py`, `contact.mjs`|
|A working viewer|Read shading, capture matched passes and export expression samples|`luma.mjs`, `capture.mjs`, `bake.mjs`, `acting_board.py`|

For a landmark review, work in `skills/ink-character-original`. Copy `examples/shots.json` to `shots.json`, replace its sample points with real measurements and run `node scripts/review.mjs shots.json review.json`.

Use only the dependencies for your task. The proportion tool needs standard Python. The original project used Node.js 24 and Three.js 0.178.0. Run optional dependency commands in the working project. Set `FFMPEG` to use a local FFmpeg binary. Browser modules should resolve a single copy of Three.js. Blender tools use Blender's Python. See [integration and export](skills/ink-character-original/references/runtime.md).

```sh
python -m pip install "Pillow>=10" imageio-ffmpeg
npm install three@0.178.0 playwright-core@1.55.0
```

## Scope

Supply your own drawings, lock sections, patterns, rig, textures and cameras. The example character and the original application are not bundled. The gallery shows past work. No new character was made to validate the packaged tools.

`python tools/package.py` writes repository and skill archives to `dist`. Galleries are omitted by default. Use `--with-gallery` only with images cleared for distribution.

[Credits and scope](NOTICE.md) · [Review terms](LICENSE)
