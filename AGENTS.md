# D:\Video_Studio — AI Video Production Workspace Rules

1. **Low-Token Skill Loading:** Never load all skills at once. Read ONLY the 1-2 `SKILL.md` files in `.agent/skills/` matching the active task.
2. **Master Routing & Reference Analysis:** For multi-style or multi-scene videos, load `video-director` first. For 3D voxel/Minecraft lyric reels, load `voxel-lyric-video`. If given a reference video to match, run `rea-video` first to produce `reference/VIDEO.md`.
3. **Isolated Python & Audio Tools:** Always use `D:\Video_Studio\.venv\Scripts\python.exe` (and `D:\Video_Studio\.venv\Scripts\earshot.exe`) for Python/audio tools (`faster-whisper`, `edge-tts`, `librosa`, `earshot`, `rembg`, `moviepy`).
4. **Project Isolation & Standard Layout:** Whenever starting a new project in `D:\Video_Studio\projects\<slug>\`, automatically create `footage/`, `reference/`, `assets/`, and `exports/` (matching `projects\_template\`). Read raw user inputs from `footage/` and `reference/` (including `rea-video` `VIDEO.md`), store generated audio/graphics/logos in `assets/`, and save all final MP4s + 3x3 QA `contact_sheet.png` in `exports/`. Reusable engines live in `engines/`; shared brand/fonts/luts/music/sfx live in `shared-assets/`.
5. **Hybrid Hardware Rule:**
   - **Local PC:** FFmpeg editing, Remotion 2D/light 3D, HyperFrames, Earshot SFX, Whisper transcription, `edge-tts`, `librosa` beat-sync, `rembg` (stills or clips < 5s), and quick Blender `.blend` previews / low-sample Eevee checks.
   - **Google Colab GPU (T4/L4):** Blender Cycles renders (use `engines/colab-render/`), 1080p/4K 3D animations & simulations, video matting >= 5s (RVM / SAM 2), and AI video generation. Always save both `.mp4` and `.blend` for Blender renders.
6. **License Compliance:** Respect per-skill license restrictions (`video-talkcraft` is PolyForm Noncommercial — personal practice only; use `ffmpeg-skill` + `video-shotcraft` for commercial work).
7. **Mandatory QA Verification:** Before declaring any video complete, verify with `ffprobe` (duration, resolution, fps, audio) and render a 3x3 PNG contact sheet to visually inspect framing and text legibility.
