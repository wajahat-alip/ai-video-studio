---
name: video-realistic-ai
description: Workflow for generating realistic AI video clips, AI B-roll, and heavy generative GPU visuals without running heavy models locally. Routes generation to Google Colab GPU or external AI tools, then finishes assembly, SFX, beat-sync, and color grading locally.
---

# Realistic AI Video & B-Roll Workflow

Use this skill when a scene calls for photorealistic AI video clips, cinematic AI B-roll, image-to-video, or heavy generative GPU workflows.

## Strict Hardware Rule

- **NEVER** download or run heavy local AI video generation models (Wan, HunyuanVideo, CogVideoX, LTX, Stable Video Diffusion, Flux video, etc.) on the local PC.
- **Offload Generation:**
  - Either generate a clean, runnable **Google Colab GPU (T4/L4)** script (`projects\<slug>\scripts\colab_gen.py`) with model loading, prompt batching, and Google Drive / `.mp4` download, OR
  - Provide structured shot prompts (subject, lens, lighting, camera motion, negative prompt, duration, aspect ratio) for external AI video tools (Veo, Runway, Kling, Sora, Seedance, etc.) and place returned clips in `projects\<slug>\assets\ai_clips\`.

## Local Post-Production & Assembly

Once AI clips are saved into `projects\<slug>\assets\ai_clips\`:
1. **Normalize & Trim:** Match resolution, frame rate, and pixel format (`yuv420p`) locally using `ffmpeg-skill`.
2. **Custom SFX:** Generate grounded foley/ambience/whooshes offline with `D:\Video_Studio\.venv\Scripts\earshot.exe` (`earshot` / `real-sound` skill) since AI clips often lack clean audio.
3. **Beat-Sync:** Use `librosa` via `D:\Video_Studio\.venv\Scripts\python.exe` to align cuts and speed ramps to the music track.
4. **Color Grade & Polish:** Apply LUTs from `D:\Video_Studio\shared-assets\luts\` or FFmpeg `eq`/`curves`/`vignette`/film-grain filters so AI B-roll matches surrounding scenes.
5. **QA Gate:** Inspect via `ffprobe` and a 3x3 PNG contact sheet before final export.
