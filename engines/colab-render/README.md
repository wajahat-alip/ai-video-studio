# Google Colab GPU Render Kit (`engines/colab-render/`)

1. In Google Drive, create `MyDrive/Video_Studio_Colab/projects/<slug>/`.
2. Upload `enable_gpu.py` to `MyDrive/Video_Studio_Colab/`.
3. Locally in Blender, run `bpy.ops.file.pack_all()` before saving `scene.blend` (bundles fonts, HDRIs, and textures).
4. Upload `scene.blend` (and optional `song.mp3`) into `MyDrive/Video_Studio_Colab/projects/<slug>/`.
5. Open `blender_colab_render.ipynb` in Google Colab → **Runtime → Change runtime type → GPU** (**L4 preferred**, T4 fallback).
6. Run Cells 1–2 (first run caches Blender Linux tarball in Drive; repeat runs extract in seconds).
7. Set `PROJECT_NAME`, `START_FRAME`, `END_FRAME`, `SAMPLES`, `RES_X`, `RES_Y`, `FPS` in Cell 3.
8. Run Cell 4 (`enable_gpu.py` auto-selects `OPTIX`/`CUDA`, enables OpenImageDenoise, and auto-resumes skipped PNG frames).
9. Run Cell 5 to stitch the MP4 (`libx264`, CRF 18, `yuv420p`) and print `ffprobe` stats.
10. Keep **both** `scene.blend` and `final.mp4` in Drive; download `final.mp4` to `projects/<slug>/exports/` for final polish/QA.
