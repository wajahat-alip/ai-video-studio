---
name: video-thumbnail
description: Creates high-CTR YouTube thumbnails (1280x720 / 1920x1080) and vertical Reel/Short cover frames (1080x1920) on Windows using FFmpeg sharp-frame extraction, rembg subject isolation, and Pillow/HTML bold typography composition with mobile legibility checks.
---

# Video Thumbnail & Cover Generator (Windows Native)

Use this skill after exporting a video (or standalone) to generate a crisp, high-CTR YouTube thumbnail (`1280x720` / `1920x1080`) or vertical Reel/Short cover (`1080x1920`) inside `D:\Video_Studio\projects\<slug>\exports\`.

## Core Design Rules
1. **3-Element Maximum:** One expressive hero subject (or focal object), 1 short punchy text hook (**2-4 words max**, never repeat the full video title), and 1 clean background with strong depth separation.
2. **Mobile-First Readability:** Text must remain legible when scaled down to `320px` wide (phone feed). Always generate a `320px` miniature check alongside the full-res thumbnail.
3. **Color & Contrast:** High figure-ground contrast (darkened/blurred background or complementary color rim light behind subject). Avoid clutter, tiny subtext, or AI-slop neon gradients.
4. **Safe Margins:**
   - **YouTube (`1280x720` / `1920x1080`):** Keep text/faces out of the bottom-right timestamp badge (`x > 82%, y > 82%`).
   - **Reels/Shorts (`1080x1920`):** Keep focal subject & title inside the center `1080x1080` square (`y: 420-1500`) so it crops cleanly in profile grids.

## Windows Workflow (`D:\Video_Studio\.venv`)
1. **Extract Sharpest Candidate Frames:**
   Use `ffmpeg` (`thumbnail=120` or `select` around peak emotion frames) into `projects\<slug>\assets\thumb_candidates\`, then visually inspect with `read_file` to pick the sharpest frame (open eyes, clear expression).
2. **Isolate Subject (Optional Depth / Text-Behind-Subject):**
   Run `rembg` (`u2net_human_seg`) via `D:\Video_Studio\.venv\Scripts\python.exe` on the single chosen still frame (fast on CPU).
3. **Compose Thumbnail:**
   - Layer 1: Graded, slightly darkened/blurred background (`GaussianBlur` + vignette).
   - Layer 2: Bold uppercase title (`D:\Video_Studio\shared-assets\fonts\Poppins-ExtraBold.ttf` or `Khand-Bold.ttf` for Hindi/Devanagari) with subtle drop shadow — or placed cleanly behind the isolated subject.
   - Layer 3: Sharp foreground subject (`rembg` cutout) with subtle rim highlight and clean color pop.
4. **Mandatory QA Gate:**
   - Save full-res `exports\thumbnail.png` (and `< 2 MB` JPEG `exports\thumbnail.jpg` for YouTube upload limit).
   - Save a `320px`-wide miniature (`exports\thumbnail_mobile_qa.png`) and visually inspect both to confirm zero clipped letters and instant readability.
