<p align="center">
  <img src="docs/media/hero-banner.jpg" alt="AI Video Studio — Modular Windows Video Production Workspace" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-111317?style=for-the-badge&logo=windows&logoColor=E5A93C" alt="Windows" />
  <img src="https://img.shields.io/badge/Engines-Remotion%20%7C%20HyperFrames%20%7C%20Blender%205.3-111317?style=for-the-badge&labelColor=1D2129&color=E5A93C" alt="Engines" />
  <img src="https://img.shields.io/badge/Audio-Earshot%20SFX%20%7C%20Whisper%20%7C%20Edge--TTS-111317?style=for-the-badge&labelColor=1D2129&color=4B5563" alt="Audio" />
  <img src="https://img.shields.io/badge/License-MIT-111317?style=for-the-badge&labelColor=1D2129&color=22C55E" alt="MIT License" />
</p>

# AI Video Studio

A modular, low-token **AI Video Production Workspace** for Windows built for AI coding agents (Antigravity, Claude Code, Cursor, Codex). Produce talking-head Reels/Shorts, Room-Look YouTube hooks, handmade paper-collage reels, Remotion/HyperFrames motion graphics, 3D Blender & voxel lyric videos, 2D hand-painted cartoons, realistic AI B-roll edits, and high-CTR thumbnails — all from one unified workspace with a 1-click installer.

---

## What You Can Create

<p align="center">
  <img src="docs/media/capabilities-showcase.jpg" alt="6 Video Production Styles Supported by AI Video Studio" width="100%" />
</p>

| # | Video Style | Skill | Engine & Pipeline |
|---|---|---|---|
| **01** | **Editorial Talking Shorts & YouTube Hooks** | `editorial-talking-short` | Pause-free cuts, big behind-head titles, side captions, angled real posts, shot-to-timeline & chat UI via **HyperFrames + FFmpeg + Whisper/OpenCV** |
| **02** | **Handmade Paper-Collage Reels** | `paper-collage-reel` | 24fps camera + 15fps stepping cutouts, starburst/portal/iris/torn wipes, eye-aligned host cutouts & torn comment slips via **Pillow + NumPy + rembg + FFmpeg** |
| **03** | **3D Voxel & Blender Cinema** | `voxel-lyric-video` & `video-blender-3d` | Twilight glowing courtyards, 3D Devanagari/Latin blocky lyrics (`REMESH BLOCKS`), `AgX` + `Fog Glow` — **Local Blender EEVEE preview → Colab GPU Cycles render** |
| **04** | **Motion Graphics & Data Visuals** | `remotion-*`, `hyperframes-*`, `lemo-opuscar`, `map-animation`, `chart-animation` | Kinetic typography, animated charts, vector maps, 99 code-rendered film styles, and 3D Web scenes (**Remotion + Three.js/R3F/Rapier + GSAP**) |
| **05** | **2D Hand-Painted Cartoon Studio** | `video-cartoon-2d` | Expressive hand-drawn 2D character animation, boiling linework, and watercolor brush strokes (**p5.js + p5.brush** via `engines/cartoon-studio`) |
| **06** | **Thumbnails, AI B-Roll & Audio** | `video-thumbnail`, `video-realistic-ai`, `video-text-behind-person`, `earshot` | High-CTR 1280×720 thumbnails & 9:16 covers, cloud AI B-roll assembly, offline CPU SFX (`earshot`), TTS (`edge-tts`), word timestamps (`faster-whisper`), and beat-sync (`librosa`) |

---

## Hybrid Hardware & QA Pipeline

```mermaid
flowchart LR
    A["Brief / Raw Footage / Reference Video"] --> B["video-director (Master Router)"]
    B -->|"Reference URL/Clip"| R["rea-video -> VIDEO.md"]
    B -->|"Light Local Work"| L["Local PC: FFmpeg, Remotion, HyperFrames, Earshot SFX, Whisper, rembg (<5s), Blender EEVEE Preview"]
    B -->|"Heavy GPU Work"| C["Google Colab GPU (T4/L4): Blender Cycles (engines/colab-render), RVM/SAM 2 (>=5s), AI Video Gen"]
    L --> Q["Mandatory QA Gate: ffprobe + 3x3 PNG Contact Sheet"]
    C --> Q
    Q --> E["projects/<slug>/exports/final.mp4 + thumbnail.jpg"]
```

### Real Workspace Output (Automated 3×3 QA Contact Sheet)

Every finished video is automatically verified via `ffprobe` (duration, resolution, FPS, audio sync) and rendered into a 3×3 contact sheet for visual inspection before delivery:

<p align="center">
  <img src="docs/media/smoke-test-qa.png" alt="Real 3x3 QA Contact Sheet from Remotion + Earshot SFX Smoke Test" width="88%" />
</p>

---

## Quick Start (Windows 10 / 11)

1. **Clone the repository:**
   ```powershell
   git clone https://github.com/wajahat-alip/ai-video-studio.git
   cd ai-video-studio
   ```
2. **Run the 1-click installer:**
   ```powershell
   powershell -ExecutionPolicy ByPass -File .\setup.ps1
   ```
   This automatically installs missing CLIs (`ffmpeg`, `yt-dlp`, `uv`), sets up `.venv` (`faster-whisper`, `edge-tts`, `librosa`, `earshot`, `rembg`, `moviepy`, `opencv-python-headless`), downloads free Google Fonts & CC0 Poly Haven 2K HDRIs, initializes `engines/remotion-base` & `engines/cartoon-studio`, and installs all curated upstream agent skills cleanly into `.agent/skills/`.
3. **Open the folder in your AI agent** and start prompting! Every video project is automatically isolated inside `projects/<slug>/` (`footage/`, `reference/`, `assets/`, `exports/`).

---

## Workspace Architecture

```text
ai-video-studio/
├── AGENTS.md                         # Slim low-token workspace rules (< 20 lines)
├── setup.ps1                         # 1-click Windows installer
├── requirements.txt                  # Python audio/video/CV stack
├── docs/media/                       # Visual showcase banners & QA examples
├── .agent/skills/                    # Modular skills (loaded 1-2 at a time)
│   ├── video-director/               # Master multi-scene router & QA gate
│   ├── editorial-talking-short/      # 9:16 shorts & 16:9 Room-Look hooks
│   ├── paper-collage-reel/           # 24fps/15fps handmade paper-collage engine
│   ├── voxel-lyric-video/            # 3D Blender 5.3+ voxel lyric reels + Colab GPU
│   ├── video-blender-3d/             # Local EEVEE preview + Colab Cycles render
│   ├── video-cartoon-2d/             # 2D hand-painted p5.brush cartoon wrapper
│   ├── video-text-behind-person/     # 3-layer compositing (local <5s / Colab >=5s)
│   ├── video-realistic-ai/           # Cloud AI B-roll + local FFmpeg/Earshot finish
│   └── video-thumbnail/              # High-CTR YouTube & Reel cover generator
├── engines/
│   ├── colab-render/                 # Reusable Google Colab GPU Cycles kit (.ipynb + enable_gpu.py)
│   ├── remotion-base/                # Auto-scaffolded by setup.ps1
│   └── cartoon-studio/               # Auto-cloned by setup.ps1
├── shared-assets/                    # brand/, fonts/, hdris/, luts/, music/, sfx/, voxel-assets/
└── projects/
    └── _template/                    # Standard 4-folder layout: footage/, reference/, assets/, exports/
```

---

## Credits & License

- Original workspace architecture, `AGENTS.md`, `setup.ps1`, `engines/colab-render/`, and custom/Windows-ported skills are licensed under the [MIT License](LICENSE).
- See [CREDITS.md](CREDITS.md) for full attribution to all upstream open-source tools, skills, fonts, and CC0 HDRIs installed via `setup.ps1`.
