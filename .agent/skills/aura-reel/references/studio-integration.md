# Unified Video Studio Integration & Engine Protection Rules (`aura-reel`)

## 1. Engine Protection Rule (Never Mutate Core Engine)
- Keep `D:\Video_Studio\.agent\skills\aura-reel\engine\` **clean and reusable**.
- **NEVER** overwrite `engine/film.js`, `engine/starter.js`, or `engine/setup.js` for a project.
- **NEVER** reuse `aura-reel/music/aura-eyes.mp3` by default unless the user explicitly asks for it; always declare explicit `"music": {"file": "..."}` or `"music": false` in the project's `sound.json`.

## 2. Per-Project Isolation (`D:\Video_Studio\projects\roblox\<slug>\`)
Every new Roblox / Aura reel lives in its own isolated folder:
- `projects\roblox\<slug>\footage\` — any raw reference/audio inputs
- `projects\roblox\<slug>\reference\` — story brief, script, shot list, `VIDEO.md`
- `projects\roblox\<slug>\assets\` — project's own `film.js`, `sound.json`, custom characters (`hero.js`), `voices/`, and project-specific music track
- `projects\roblox\<slug>\exports\` — low-res draft (`draft.mp4`), contact sheets, final renders (`final.mp4`, `final_no-song.mp4`)

Pass the project's film script via `M=` (and `PROJ_DIR` once mounted in `render.mjs`) and run `sound.mjs` against `projects\roblox\<slug>\assets\sound.json` so `engine/` remains untouched.

## 3. Windows PowerShell Syntax
Never use bash `S=.4 Q=.8 node ...` in PowerShell 5.1. Always set env vars explicitly:
```powershell
$env:S=".4"; $env:Q=".8"; $env:M="/proj/assets/film.js"; node render.mjs still "D:\Video_Studio\projects\roblox\<slug>\exports\stills" 1.2 6.9
```

## 4. Mandatory Preview-First Approval Gate
1. Render fast low-res stills (`S=.25 Q=.3`, `J=1`) and a low-res draft with full audio + `check.mjs` jump check.
2. **STOP and wait for user approval** before running any full-resolution (`S=1 Q=1`) final render.
3. Verify final MP4 with `ffprobe` and a 3x3 PNG contact sheet in `exports/`.

## 5. Permanent Hardware Render Guardrail (Local AMD R5 430 -> Colab GPU)
- **Measured Local Benchmark:** `112.45 s/frame` at `S=.4 Q=.8` on local `AMD Radeon R5 430` (ANGLE D3D11).
- **Local PC (`D:\Video_Studio`) Only For:** Authoring (`assets/film.js`, `assets/sound.json`), fast keyframe stills (`S=.25 Q=.3`, `1` browser worker), and low-res timing/QA checks.
- **Hard Local Limit:** **NEVER** run a multi-second Full HD (`1080x1920`, `S=1`) final render locally on the AMD R5 430 unless the user explicitly overrides this rule.
- **Colab GPU Offload Rule:** Once local stills/draft QA are approved by the user, offload the final `1080x1920` 24fps render to **Google Colab GPU** (L4 preferred, T4 fallback, Linux Chrome/Vulkan/EGL, chunked checkpoint backups, and mandatory `colab stop` teardown after MP4 verification).
