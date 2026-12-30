"""Blender headless Cycles GPU setup & auto-resume helper for Google Colab.

Usage:
    blender -b scene.blend -P enable_gpu.py -o //frames/frame_#### -F PNG -s 1 -e 300 -a
"""

import os
import bpy

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"

# Auto-detect OPTIX first, then CUDA; disable CPU fallback unless no GPU exists
prefs = bpy.context.preferences.addons["cycles"].preferences
selected_backend = None
gpu_count = 0

for backend in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = backend
        prefs.refresh_devices()
        gpus = [d for d in prefs.devices if d.type == backend]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == backend
            selected_backend = backend
            gpu_count = len(gpus)
            break
    except Exception as exc:
        print(f"[enable_gpu] Backend {backend} unavailable: {exc}")

if selected_backend is None:
    print("[enable_gpu] WARNING: No OPTIX/CUDA GPU detected; falling back to CPU.")
    prefs.compute_device_type = "NONE"
    scene.cycles.device = "CPU"
else:
    print(f"[enable_gpu] Enabled {gpu_count} {selected_backend} GPU device(s) (CPU disabled).")

# Optional env overrides from Colab config cell
if os.environ.get("BLENDER_SAMPLES"):
    scene.cycles.samples = int(os.environ["BLENDER_SAMPLES"])
if os.environ.get("BLENDER_RES_X"):
    scene.render.resolution_x = int(os.environ["BLENDER_RES_X"])
if os.environ.get("BLENDER_RES_Y"):
    scene.render.resolution_y = int(os.environ["BLENDER_RES_Y"])
if os.environ.get("BLENDER_FPS"):
    scene.render.fps = int(os.environ["BLENDER_FPS"])

# Denoising (OpenImageDenoise)
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.use_adaptive_sampling = True

# Auto-resume: skip frames already rendered on disk
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.use_overwrite = False
scene.render.use_placeholder = True

print(
    f"[enable_gpu] Ready | {scene.render.resolution_x}x{scene.render.resolution_y} "
    f"@ {scene.render.fps}fps | {scene.cycles.samples} samples | "
    f"overwrite={scene.render.use_overwrite} placeholder={scene.render.use_placeholder}"
)
