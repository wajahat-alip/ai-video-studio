---
name: video-blender-3d
description: Hybrid 3D Blender video production workflow combining local PC preview/syntax checks with Google Colab GPU (T4/L4) Cycles rendering. Use for 3D product renders, camera flythroughs, physics/cloth/VFX animations, lighting, and compositing in Blender.
---

# Blender Hybrid 3D Skill (Local Preview + Colab GPU Render)

## Local Blender Installation
- Detected executable: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`
- Quick CLI syntax/preview check:
  ```powershell
  & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python script.py
  ```

## Strict Hybrid Hardware Rule
- **Local PC Blender:** `.blend` preview, Python `bpy` script syntax check, scene inspection, and quick low-sample Eevee test frames ONLY.
- **Google Colab GPU (T4/L4):** ALL Cycles renders, 1080p/4K animations, physics/fluid/cloth simulations, and heavy multi-frame renders.
- **Always save BOTH `.mp4` and `.blend`** when rendering on Colab so scenes remain editable and reproducible.

## Core Reference Modules (`references/`)
Read ONLY the 1-2 reference files needed for the active step:
- `references/blender-director.md` — Shot planning and 3D scene direction
- `references/scene-assembly.md` — Layout, scale, collections, and staging
- `references/camera-cinematography.md` — Lenses, DOF, framing, and camera rigs
- `references/lighting.md` — Three-point, HDRI, volumetric, and moody lighting
- `references/materials.md` — Principled BSDF, procedural shaders, and PBR setup
- `references/animation.md` — Keyframes, F-curves, easing, and motion paths
- `references/rendering.md` — Eevee local preview vs. Cycles GPU render settings
- `references/compositing.md` — Post-render glare, color management, and passes

## Workflow
1. Keep all `.py`, `.blend`, and render outputs inside `D:\Video_Studio\projects\<slug>\`.
2. Build and syntax-check the `bpy` scene script locally (low-sample Eevee still to verify framing).
3. Generate a Google Colab GPU render script (Cycles `OPTIX`/`CUDA`, denoiser enabled) that outputs both `scene.blend` and `render.mp4`.
4. Verify final video with `ffprobe` and a 3x3 PNG contact sheet in `projects\<slug>\qa\`.
