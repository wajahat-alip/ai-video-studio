# AI Video Studio

A modular, low-token **AI Video Production Workspace** for Windows built for AI coding agents (Antigravity, Claude Code, Cursor, Codex). Create talking-head Reels/Shorts, Room-Look YouTube hooks, handmade paper-collage reels, Remotion/HyperFrames motion graphics, 3D Blender & voxel lyric videos, 2D hand-painted cartoons, realistic AI B-roll edits, and high-CTR thumbnails — all from one unified workspace.

## Architecture

```text
AI-Video-Studio/
├── AGENTS.md                         # Slim low-token workspace rules (< 20 lines)
├── setup.ps1                         # 1-click Windows installer (CLI, .venv, engines, upstream skills)
├── requirements.txt                  # Python audio/video/CV stack
├── .agent/skills/                    # Modular skills (loaded 1-2 at a time to save tokens)
│   ├── video-director/               # Master multi-scene router & QA gate
│   ├── editorial-talking-short/      # 9:16 shorts & 16:9 Room-Look YouTube hooks (Windows native)
│   ├── paper-collage-reel/           # 24fps/15fps handmade paper-collage engine (Windows native)
│   ├── voxel-lyric-video/            # 3D Blender 5.3+ voxel lyric reels + Colab GPU pipeline
│   ├── video-blender-3d/             # Hybrid local Eevee preview + Colab Cycles GPU render
│   ├── video-cartoon-2d/             # 2D hand-painted p5.brush character animation wrapper
│   ├── video-text-behind-person/     # 3-layer compositing (local <5s rembg / Colab RVM >=5s)
│   ├── video-realistic-ai/           # Cloud/Colab AI B-roll + local FFmpeg/Earshot/librosa finish
│   └── video-thumbnail/              # High-CTR YouTube (1280x720) & Reel cover generator
├── engines/
│   ├── colab-render/                 # Reusable Google Colab GPU Cycles kit (enable_gpu.py + .ipynb)
│   ├── remotion-base/                # Auto-scaffolded by setup.ps1 (Remotion + Tailwind + Three.js/R3F/Rapier/GSAP)
│   └── cartoon-studio/               # Auto-cloned by setup.ps1 (ClaudeAnimationBase)
├── shared-assets/                    # Reusable brand/, fonts/, hdris/, luts/, music/, sfx/, voxel-assets/
└── projects/
    └── _template/                    # Standard 4-folder layout: footage/, reference/, assets/, exports/
```

## Quick Start (Windows 10/11)

1. Clone this repository:
   ```powershell
   git clone https://github.com/wajahat-alip/ai-video-studio.git
   cd ai-video-studio
   ```
2. Run the 1-click setup script:
   ```powershell
   powershell -ExecutionPolicy ByPass -File .\setup.ps1
   ```
   This installs missing CLIs (`ffmpeg`, `yt-dlp`, `uv`), sets up `.venv` (`faster-whisper`, `edge-tts`, `librosa`, `earshot`, `rembg`, `moviepy`, `opencv-python-headless`), downloads free Google Fonts & CC0 Poly Haven HDRIs, initializes the Remotion & Cartoon base engines, and installs curated upstream skills.
3. Open the folder as your workspace in your AI agent and prompt your first video! Every project is automatically isolated inside `projects/<slug>/` (`footage/`, `reference/`, `assets/`, `exports/`).

## Hybrid Hardware Philosophy
- **Local PC (Fast & Free):** FFmpeg editing, Remotion 2D/light 3D, HyperFrames, `earshot` offline CPU SFX, `faster-whisper` word timestamps, `edge-tts` voiceover, `librosa` beat-sync, `rembg` stills/<5s cutouts, and quick Blender EEVEE previews.
- **Google Colab GPU (T4 / L4):** Heavy Blender Cycles renders (`engines/colab-render/`), 1080p/4K 3D simulations, long video matting (`>=5s` via RVM/SAM 2), and generative AI video clips.

## Credits & License
- Original workspace architecture, `AGENTS.md`, `setup.ps1`, `engines/colab-render/`, and custom/Windows-ported skills are licensed under the [MIT License](LICENSE).
- See [CREDITS.md](CREDITS.md) for full attribution to all upstream open-source projects, skills, fonts, and CC0 HDRIs installed via `setup.ps1`.
