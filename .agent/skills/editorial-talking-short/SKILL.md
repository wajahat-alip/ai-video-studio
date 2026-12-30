---
name: editorial-talking-short
description: Edits a raw talking-head recording into a high-craft vertical Reel/Short (9:16, 15-60s) or horizontal YouTube hook (16:9, 10-25s) on Windows using HyperFrames + FFmpeg + local Python helpers. Covers pause-free speech cutting, big titles behind the head, side-of-head captions, explaining motion (rolling numbers, counters, ticks, step windows, archive cards, angled real posts, live shot-to-timeline, chat UI), generated-shot lip-sync rules, and strict editorial taste/QA.
---

# Editorial Talking Short & Room-Look Motion (Windows Native)

Native Windows port combining the 23-iteration editorial taste rules (`references/taste.md`, `references/scenes.md`, `references/generation.md`) and Room-Look motion architecture (`references/room-look.md`). Renders cleanly via **HyperFrames (HTML/CSS/GSAP -> MP4)** and **FFmpeg** — zero macOS Swift or After Effects dependencies.

## Windows Toolchain (`D:\Video_Studio\.venv`)
- **Word timestamps (`faster-whisper` + audio-onset refinement):**
  `D:\Video_Studio\.venv\Scripts\python.exe "<skill>/scripts/whisper_words.py" audio.wav words.json --lang en`
- **Face tracking & person cutouts (OpenCV + `rembg`):**
  `D:\Video_Studio\.venv\Scripts\python.exe "<skill>/scripts/win_faces_cutouts.py" heads frames_dir/ faces.json`
  `D:\Video_Studio\.venv\Scripts\python.exe "<skill>/scripts/win_faces_cutouts.py" masks frames_dir/ masks_dir/`
  *(Hybrid Hardware Rule: run `rembg` locally only on stills or clips < 5s; for clips >= 5s use Google Colab RVM/SAM 2 per `video-text-behind-person`.)*
- **Clip stutter repair & camera path smoothing (FFmpeg `minterpolate` + Savitzky-Golay/EMA):**
  `D:\Video_Studio\.venv\Scripts\python.exe "<skill>/scripts/win_smooth.py" clip input.mp4 repaired.mp4 --fps 30`
  `D:\Video_Studio\.venv\Scripts\python.exe "<skill>/scripts/win_smooth.py" track faces.json smooth_faces.json --method savgol`

## End-to-End Workflow (Standard 4-Folder Project Layout)
1. **Isolate Project:** Create `D:\Video_Studio\projects\<slug>\` with `footage/`, `reference/`, `assets/`, `exports/`. Inspect raw footage (`ffprobe`) and fix flat/grey color once before cutting or masking.
2. **Transcribe & Cut Speech:** Extract clean WAV from `footage/`, run `whisper_words.py`, correct names/jargon, cut false starts and pauses > 0.3s (keep 0.08-0.13s natural air and breaths at cuts; never slow down footage to fill time).
3. **Plan by Thought (Before Animating):** Write a scene table anchored to spoken words: `[start, end, spoken words, what viewer must understand, explaining movement, cut reason]`.
   - Read [references/taste.md](references/taste.md) (what looks cheap vs. expensive).
   - Read [references/scenes.md](references/scenes.md) (explaining devices: `roll`, `counter`, `ticks`, `steps`, `around`, `tilt`, cards, behind-head titles).
   - Read [references/room-look.md](references/room-look.md) (Room-Look 3-layer depth, `scene_camera(t)`, angled posts, shot-to-timeline, clip-into-chat, YouTube 16:9 hooks).
4. **Render via HyperFrames / FFmpeg:**
   - Build scenes as frame-deterministic HTML/CSS/GSAP (`npx hyperframes`) or FFmpeg compositing (`alphamerge` + `overlay` for titles behind the head).
   - **Three type voices max:** bold grotesque title (behind or beside head), narrow serif on 1 accent plate (if editorial style), small captions beside head (64px) or chest height that ride with the camera. Never repeat a word in both title and caption.
   - **Safe Zone (9:16 1080x1920):** Keep all text, faces, and hero cards inside `x: 120-960`, `y: 250-1600`, and `x <= 845` below `y: 1135` (exact mask: `assets/safezone.png`).
5. **Optional Generated Shots:** Finish the real-footage cut first. If generated shots add real value, read [references/generation.md](references/generation.md) and send a 1-line-per-shot proposal before generating. Always repair stutter (`win_smooth.py`) and verify lip-sync (`<= 0.08s` drift).
6. **Sound:** Voice leads. No gratuitous whooshes on moves/transitions; use subtle real-world foley via `D:\Video_Studio\.venv\Scripts\earshot.exe` only for visible physical actions (click, tick, paper, key). Music (only if supplied/licensed) sits ~20 dB under speech.
7. **Mandatory QA Gate:**
   - Verify `exports/final.mp4` with `ffprobe` (duration, resolution, fps, audio sync).
   - Render 3x3 PNG contact sheet (`exports/contact_sheet.png`) and inspect visually: eyes/mouth never covered, readable contrast, safe-zone compliance, no frozen holds, alternating framing sizes (`wide / medium / close`), and clear motivation for every cut.
