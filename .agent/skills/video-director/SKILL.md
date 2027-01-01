---
name: video-director
description: Master router and orchestrator for multi-style AI video production inside D:\Video_Studio. Use when planning, directing, or assembling a multi-scene video, matching a reference video, or coordinating specialist skills, SFX, music beat-sync, and final QA.
---

# Video Director (Master Router)

Use this skill first for any multi-scene or multi-style video brief inside `D:\Video_Studio`.

## Workflow

1. **Isolate Project Folder (Standard Layout)**
   - Whenever starting a new project in `D:\Video_Studio\projects\<slug>\`, automatically create (or copy from `projects\_template\`) these 4 subfolders:
     - `footage/` — raw user video clips
     - `reference/` — scripts, screenshots, inspiration clips, and `rea-video` `VIDEO.md`
     - `assets/` — project-specific logos, photos, voiceovers, generated SFX, and graphics
     - `exports/` — final rendered MP4s and 3x3 QA `contact_sheet.png`
   - Read raw user inputs from `footage/` and `reference/`, store generated audio/graphics in `assets/`, and save all final videos + QA contact sheets in `exports/`. Reusable brand/media live in `shared-assets/` (`brand/`, `fonts/`, `luts/`, `music/`, `sfx/`). Never clutter the workspace root or `engines/`.

2. **Reference Video Analysis (If Provided)**
   - If the user supplies a reference video or URL to match pacing, layout, or style, load and run the `rea-video` skill first to generate `projects\<slug>\reference\VIDEO.md`.

3. **Scene Breakdown & Low-Token Skill Routing**
   - Split the brief into numbered scenes (`S01`, `S02`, ...), specifying duration, aspect ratio, narration/text, and visual style.
   - For each scene, select **ONLY 1-2 specialist skills** from `.agent/skills/` (never load all skills at once):
     - Motion graphics / code video: `remotion-*`, `hyperframes-*`, `lemo-opuscar`, `kinetic-typography*`, `chart-animation`, `map-animation*`, `explainer-video`, `lower-thirds`
     - Editorial talking shorts & paper-collage reels: `editorial-talking-short` (9:16 shorts / 16:9 Room-Look hooks), `paper-collage-reel` (24fps/15fps handmade paper collage)
     - Product promos / shot craft: `video-shotcraft`, `anything2explainer`
     - 3D Web / Three.js: `threejs-*` (inside `engines/remotion-base`)
     - 3D Blender: `video-blender-3d` (local Eevee check -> Colab GPU Cycles render)
     - Roblox / "In the Town" / "Aura" blocky 3D WebGL reels ONLY: `aura-reel` (projects in `projects/roblox/<slug>/`; isolated from `voxel-lyric-video`, `editorial-talking-short`, and `paper-collage-reel`; mandatory low-res preview + QA check + user approval before full-res render)
     - 2D Hand-painted cartoon: `video-cartoon-2d` (`engines/cartoon-studio`)
     - Text behind person: `video-text-behind-person`
     - Realistic AI clips / B-roll: `video-realistic-ai`
     - FFmpeg assembly / grading / Remotion bridge: `ffmpeg-skill`, `remotion-ffmpeg-skill`
     - Thumbnails & cover frames: `video-thumbnail` (1280x720 YouTube / 1080x1920 Reel covers)
     - Personal non-commercial talking-head only: `video-talkcraft`

4. **Voice, SFX & Music Beat-Sync (Local `.venv`)**
   - Always invoke Python tools via `D:\Video_Studio\.venv\Scripts\python.exe`.
   - TTS voiceover: `edge-tts`; transcription/word timestamps: `faster-whisper`.
   - Custom offline SFX: `D:\Video_Studio\.venv\Scripts\earshot.exe` (load `earshot` / `real-sound` skill).
   - Music beat detection & cut alignment: `librosa` (`beat_track` / onset frames) to snap scene cuts and kinetic beats to the track.

5. **Final Stitch & Mandatory QA Gate**
   - Stitch scenes + mixed audio (dialogue, SFX, ducked music) with `ffmpeg` into `projects\<slug>\exports\final.mp4`.
   - Verify with `ffprobe` (duration, resolution, fps, audio streams, codec).
   - Render a 3x3 PNG contact sheet (`projects\<slug>\exports\contact_sheet.png`) using FFmpeg `fps` + `tile=3x3` filter and visually inspect framing, safe margins, and text legibility before reporting completion.
