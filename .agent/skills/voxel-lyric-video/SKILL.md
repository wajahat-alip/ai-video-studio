---
name: voxel-lyric-video
description: Create 3D Minecraft/voxel cinematic lyric reels, blocky 3D song animations, twilight glowing courtyard/lantern scenes, and 3D Devanagari or English lyric animations in Blender 5.3.1 using a hybrid local EEVEE preview + Google Colab GPU Cycles render pipeline.
---

# 3D Voxel Cinematic Lyric Video (`Blender 5.3.1` + Hybrid Colab GPU)

## 1. Verified Blender 5.3.1 API Rules (Live-Probed — Zero Guessed Names)

- **Executable:** `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`
- **Render Engines:** `scene.render.engine = "BLENDER_EEVEE"` (local preview) or `"CYCLES"` (Colab GPU final).
- **Color Management:**
  ```python
  scene.view_settings.view_transform = "AgX"
  scene.view_settings.look = "AgX - Medium High Contrast"  # Also valid: "None", "AgX - High Contrast", "AgX - Punchy"
  ```
- **Compositor (`scene.node_tree` and `CompositorNodeComposite` do NOT exist in 5.3.1!):**
  ```python
  ng = bpy.data.node_groups.new("MainComp", "CompositorNodeTree")
  ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
  scene.compositing_node_group = ng
  rl = ng.nodes.new("CompositorNodeRLayers")
  glare = ng.nodes.new("CompositorNodeGlare")
  out = ng.nodes.new("NodeGroupOutput")
  # Socket inputs (NOT node attributes!): exact enum is "Fog Glow" (NOT "FOG_GLOW")
  glare.inputs["Type"].default_value = "Fog Glow"
  glare.inputs["Threshold"].default_value = 0.8
  glare.inputs["Strength"].default_value = 0.6
  glare.inputs["Size"].default_value = 0.5
  ng.links.new(rl.outputs["Image"], glare.inputs["Image"])
  ng.links.new(glare.outputs["Image"], out.inputs["Image"])
  ```
- **3D Voxel Text + Remesh + Principled BSDF + Pack:**
  ```python
  font_curve = bpy.data.curves.new(name="LyricCurve", type="FONT")
  font_curve.font = bpy.data.fonts.load(font_path)
  font_curve.body = lyric_line
  font_curve.extrude = 0.18
  obj = bpy.data.objects.new(name="LyricObj", object_data=font_curve)
  bpy.context.collection.objects.link(obj)
  bpy.context.view_layer.objects.active = obj
  obj.select_set(True)
  bpy.ops.object.convert(target="MESH")
  rem = obj.modifiers.new(name="VoxelRemesh", type="REMESH")
  rem.mode = "BLOCKS"
  rem.octree_depth = 5
  mat = bpy.data.materials.new(name="LyricMat")
  mat.use_nodes = True
  bsdf = mat.node_tree.nodes.get("Principled BSDF")
  bsdf.inputs["Roughness"].default_value = 0.15
  bsdf.inputs["Emission Color"].default_value = (1.0, 0.72, 0.25, 1.0)
  bsdf.inputs["Emission Strength"].default_value = 4.0
  obj.data.materials.append(mat)
  bpy.ops.file.pack_all()  # MANDATORY before saving scene.blend
  ```

## 2. Shared Assets
- **Fonts:** `D:\Video_Studio\shared-assets\fonts\` (`NotoSansDevanagari-Bold.ttf`, `Khand-Bold.ttf`, `Poppins-ExtraBold.ttf`, `PressStart2P-Regular.ttf`, `Silkscreen-Bold.ttf`)
- **HDRIs (2K CC0):** `D:\Video_Studio\shared-assets\hdris\` (`dikhololo_night_2k.hdr`, `venice_sunset_2k.hdr`)
- **Voxel Add-on Zip:** `D:\Video_Studio\engines\blender-addons\MCprep_addon.zip` (note: v3.6.3 targets Blender 2.83–5.2; verify before enabling in 5.3.1)
- **Colab Render Kit:** `D:\Video_Studio\engines\colab-render\` (`enable_gpu.py`, `blender_colab_render.ipynb`, `README.md`)

## 3. End-to-End Production Pipeline

- **Step A — Project Layout & Reference Analysis:**
  Create `D:\Video_Studio\projects\<slug>\` with `footage/`, `reference/`, `assets/`, `exports/`.
  If `reference/ref.mp4` exists, run `rea-video` first to extract `reference/VIDEO.md` (shot durations, palette, camera pacing).
- **Step B — Audio & Lyric Sync (`.venv`):**
  Use `D:\Video_Studio\.venv\Scripts\python.exe` with `faster-whisper` (word timestamps) + `librosa` (BPM & beat onsets), or accept user-supplied timestamped lyrics JSON in `reference/`.
- **Step C — Modular Blender Python (`bpy`) Scene Build:**
  1. **Lighting Recipes:**
     - *Warm-vs-Cool Twilight:* `dikhololo_night_2k.hdr` (indigo/purple ambient) + warm amber fairy lights/lantern point lights (`2700K`–`3200K`).
     - *Golden-Hour Sunset:* `venice_sunset_2k.hdr` or Nishita sky sun disc.
     - *Atmosphere & Bloom:* Volumetric Scatter cube for subtle god-rays + Compositor `Fog Glow` + `AgX - Medium High Contrast`.
  2. **Viral Material Presets:** Glossy reflective checkered courtyard floor & water (`Roughness 0.08–0.18`), emissive lanterns/voxel hearts.
  3. **Automated 3D Voxel Lyrics:** Load verified Devanagari/Latin/Pixel font from `shared-assets/fonts/`, extrude, apply `REMESH` (`BLOCKS`), assign two-tone or emissive materials, animate pop-in/rise/shatter synced to timestamps facing the camera.
  4. **Camera & Particles:** Smooth Bezier orbital/crane sweeps, whip-pan transitions with Motion Blur ON, Depth of Field, floating petals/sparks particle system.
  5. **Mandatory Packaging:** Call `bpy.ops.file.pack_all()` before saving `assets/scene.blend` so fonts, HDRIs, and textures travel inside `.blend` to Colab.
- **Step D — Hybrid Local QA -> Colab GPU Render Rule:**
  - **Local PC Blender:** Render ONLY 3 fast low-sample `BLENDER_EEVEE` preview frames (start, middle, end) stitched into `exports/preview_3frame.png` for approval.
  - **Full 1080x1920 30fps Cycles Render:** NEVER run locally. Package `assets/scene.blend` + `engines/colab-render/` for Google Colab GPU (`L4` preferred, `T4` fallback). Always save both `.blend` and `.mp4`.
- **Step E — Final Local Polish & QA Gate:**
  Add subtle whip-pan whooshes via `D:\Video_Studio\.venv\Scripts\earshot.exe`, mix/grade with `ffmpeg-skill`, verify via `ffprobe`, and render a 3x3 PNG contact sheet to `exports/contact_sheet.png`.
