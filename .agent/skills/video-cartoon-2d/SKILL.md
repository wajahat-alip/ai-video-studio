---
name: video-cartoon-2d
description: 2D hand-painted cartoon character animation engine built on p5.js and p5.brush located at D:\Video_Studio\engines\cartoon-studio (ClaudeAnimationBase). Use for expressive hand-drawn 2D character animations, boiling linework, watercolor/brush strokes, storyboards, and contact-sheet-verified animated shorts.
---

# 2D Hand-Painted Cartoon Studio (`engines/cartoon-studio`)

This skill wraps the reusable `p5.js` + `p5.brush` animation engine installed at:
`D:\Video_Studio\engines\cartoon-studio`

## Required Reading Before Animating

Before writing any scene code, read:
- `D:\Video_Studio\engines\cartoon-studio\ANIMATION_GUIDE.md` (rules, workflow, timing, character animation principles, and full API).

## Key Engine Files

- `src/clawd.js` — Character rig (views, emotions, eyes, mouths, hats, emotes, dances; swap or extend for custom characters).
- `src/core.js` — Painting, timing, motion helpers, camera, lighting, and paper textures.
- `src/timeline.js` — Shots, loops, and brush-wipe transitions.
- `src/config.js` — Video length and tempo.
- `src/scenes/` — Scene scripts (`demo.js` is the reference example).
- `render.mjs` — Headless Chromium + FFmpeg renderer (contact sheets, frame strips, crops, stills, and MP4 output).
- `studio.html` — Interactive browser scrubber (`?loop=emotions`, `?loop=views`).

## Workflow & Project Isolation

1. Keep final outputs and project-specific scene copies inside `D:\Video_Studio\projects\<slug>\`.
2. Storyboard first, then build shot by shot.
3. Render contact sheets to verify framing, poses, and transitions before rendering full MP4s:
   ```powershell
   Set-Location D:\Video_Studio\engines\cartoon-studio
   node render.mjs --sheet=0,1,2,3,4,5 --out="D:\Video_Studio\projects\<slug>\qa\sheet.jpg"
   node render.mjs --clip --out="D:\Video_Studio\projects\<slug>\renders\cartoon.mp4"
   ```
4. **Performance Note:** On integrated GPUs without dedicated VRAM, heavy `p5.brush` watercolor fills render slowly per frame. Prefer lighter brush fills or hatching for fast local iteration; pass `--chrome=<path>` or set `CHROME_PATH` if Chrome is not auto-detected.
