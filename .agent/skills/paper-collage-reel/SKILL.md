---
name: paper-collage-reel
description: Handmade 24fps/15fps paper-collage vertical reel engine (1080x1920) ported to native Windows (Pillow + NumPy + OpenCV + rembg + FFmpeg). Use for paper-collage creator intros, starburst/portal/iris/torn-paper wipes, eye-aligned cut-out heads, red carpet / typewriter / projector / turntable camera / bloom scenes, and torn-paper comment slips.
---

# Paper Collage Reel (Windows Native Engine)

Native Windows port of the handmade paper-collage engine (`assets/look/final_1fps.jpg` reference style). All macOS Swift (`cutouts.swift`, `faces.swift`) and HelveticaNeue dependencies have been replaced with `D:\Video_Studio\.venv` (`rembg`, `opencv-python-headless`, `Pillow`, `numpy`, `faster-whisper`) + Windows/shared-assets fonts. Renders final MP4 directly via FFmpeg (optional DaVinci Resolve notes live in `references/resolve-notes.md`).

## Core Rules (Read References Before Planning)
- [references/collage.md](references/collage.md) — Target visual contract, palette (`BONE`, `SAND`, `LEMON`, `BLUE`, `RED`, `INK`), 24fps camera vs. 15fps cutout stepping, `reel.json` schema.
- [references/scenes.md](references/scenes.md) — Built-in scene types (`red_carpet`, `question`, `photo_cards`, `drive`, `spin`, `paper`, `bloom`, `comments`, `typewriter`, `projector`, `host`, `clip`) and transitions (`star`, `torn`, `diagonal`, `roll`, `portal`, `iris`, `pan`).
- [references/cuts.md](references/cuts.md) — Cut motivation rules and locked eye-aligned face sizing.
- [references/do_and_dont.md](references/do_and_dont.md), [references/qa.md](references/qa.md), [references/sound.md](references/sound.md), [references/host_and_art.md](references/host_and_art.md).

## Windows CLI Commands (`D:\Video_Studio\.venv\Scripts\python.exe`)
Keep every project isolated in `D:\Video_Studio\projects\<slug>\` (`footage/`, `reference/`, `assets/`, `exports/`):

```powershell
$PY = "D:\Video_Studio\.venv\Scripts\python.exe"
$S  = "D:\Video_Studio\.agent\skills\paper-collage-reel\scripts"

# 1. Word-level transcription + onset refinement
& $PY "D:\Video_Studio\.agent\skills\editorial-talking-short\scripts\whisper_words.py" voice.wav raw_words.json --format list
& $PY "$S\words.py" voice.wav raw_words.json words.json

# 2. Cut out host heads / body / bust (rembg + OpenCV eyes metadata)
& $PY "$S\cutouts.py" footage\host.mp4 assets\cutouts heads --t 0.5 1.2 3.6
& $PY "$S\cutouts.py" footage\host.mp4 assets\cutouts body --t 0.5

# 3. Render torn-paper Instagram comment slips (optional)
& $PY "$S\comments.py" reference\comments.json assets\slips

# 4. Validate, inspect, and render final MP4
& $PY "$S\render.py" reel.json check
& $PY "$S\render.py" reel.json contrast
& $PY "$S\render.py" reel.json faces
& $PY "$S\render.py" reel.json sheet --step 10 --zones
& $PY "$S\render.py" reel.json preview
```

## Hybrid Hardware & QA Gate
- **Cutouts (`bust` mode):** Only run local `rembg` on stills or short sequences (`<= 120` frames / `5s` at 24fps). For longer moving cutouts, offload matting to Google Colab (RVM / SAM 2).
- **Safe Zone:** All captions, faces, ink marks, and main cards stay inside `assets/safezone.png` (`x: 120-960`, `y: 250-1600`, `x <= 845` below `y: 1135`).
- **Final QA:** Always run `check`, `contrast`, `faces`, `ffprobe`, and visually inspect the contact sheet before declaring done.
