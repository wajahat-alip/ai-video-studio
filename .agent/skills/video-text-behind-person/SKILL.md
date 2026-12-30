---
name: video-text-behind-person
description: Three-layer compositing workflow for animated text, titles, or graphics placed behind a speaking person or foreground subject (background -> animated text -> alpha-masked subject). Enforces local vs. Google Colab GPU matting rules.
---

# Text Behind Person (3-Layer Compositing)

Use this skill when placing animated typography, titles, callouts, or graphics **behind** a speaking person or foreground subject.

## Architecture (3 Layers)

1. **Layer 1 (Bottom):** Original footage (background plate).
2. **Layer 2 (Middle):** Animated text/typography layer with transparent alpha (rendered via Remotion, HyperFrames, or FFmpeg `drawtext`/WebM with alpha).
3. **Layer 3 (Top):** Foreground subject isolated with a clean alpha matte/mask, composited over Layer 2.

## Strict Hardware Routing Rule

- **Stills or clips under 5 seconds (Local CPU):**
  - Use `rembg` inside `D:\Video_Studio\.venv\Scripts\python.exe` to extract PNG frames with alpha or an alpha mask video.
  - Keep frame count small; do not run `rembg` on long high-res clips locally.
- **Clips 5 seconds or longer (Google Colab GPU Required):**
  - **NEVER** run long video matting locally (will freeze or crawl on CPU).
  - Generate a self-contained Google Colab GPU Python script/notebook using **Robust Video Matting (RVM)** or **SAM 2** to process the uploaded clip on a T4/L4 GPU and export a clean grayscale alpha matte (`mask.mp4`) or ProRes 4444 / WebM VP9 alpha foreground (`fg_alpha.mov` / `fg_alpha.webm`).
  - Save the Colab script inside `projects\<slug>\scripts\colab_matting.py`.

## Local Compositing (FFmpeg / Remotion)

- Combine layers locally via FFmpeg `alphamerge` + `overlay` (or Remotion `<AbsoluteFill>` stacking):
  1. Apply grayscale `mask.mp4` to original clip via `alphamerge` to create transparent foreground.
  2. Overlay transparent text layer on original background.
  3. Overlay transparent foreground subject on top so the subject cleanly occludes the text.
- Always verify edge cleanliness and text legibility with a 3x3 PNG contact sheet in `projects\<slug>\qa\`.
