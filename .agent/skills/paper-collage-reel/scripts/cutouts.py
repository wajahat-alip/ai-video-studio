"""Windows native host cutout extractor (replaces macOS cutouts.swift with rembg + OpenCV).

Modes:
  heads: python cutouts.py host.mp4 out/ heads --t 0.3 0.9 1.4      -> head_*.png (stores eye coords in PNG metadata)
  body:  python cutouts.py host.mp4 out/ body  --t 0.3              -> body_*.png (person below chin)
  bust:  python cutouts.py host.mp4 out/ bust  --t 9.0 --dur 4.0    -> bust/*.png (24 fps fixed-crop sequence for drive scene)
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image as I, ImageChops as Ch, ImageDraw as D, ImageEnhance as Enh, ImageFilter as FX
from PIL.PngImagePlugin import PngInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import cl, ffmpeg


def detect_face_and_eyes(img_path: Path, face_clf, eye_clf) -> dict | None:
    bgr = cv2.imread(str(img_path))
    if bgr is None:
        return None
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    faces = face_clf.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(48, 48))
    if len(faces) == 0:
        return None
    fx, fy, fw, fh = [int(v) for v in max(faces, key=lambda b: int(b[2]) * int(b[3]))]
    roi = gray[fy:fy + int(fh * 0.65), fx:fx + fw]
    eyes = eye_clf.detectMultiScale(roi, scaleFactor=1.1, minNeighbors=4, minSize=(14, 14))
    pts = sorted([(fx + ex + ew / 2.0, fy + ey + eh / 2.0) for ex, ey, ew, eh in eyes], key=lambda p: p[0])
    if len(pts) >= 2:
        left_eye, right_eye = pts[0], pts[-1]
    else:
        left_eye = (fx + fw * 0.33, fy + fh * 0.38)
        right_eye = (fx + fw * 0.67, fy + fh * 0.38)
    # Approximate jawline arc along lower face ellipse for clean head cutout
    cx, cy = fx + fw / 2.0, fy + fh * 0.56
    rx, ry = fw * 0.52, fh * 0.50
    angles = np.linspace(np.pi, 0.0, 17)
    jaw = [[float(cx + rx * np.cos(a)), float(cy + ry * np.sin(a))] for a in angles]
    return {
        "box": [[float(fx), float(fy), float(fw), float(fh)]],
        "left": [[float(left_eye[0]), float(left_eye[1])]],
        "right": [[float(right_eye[0]), float(right_eye[1])]],
        "contour": jaw,
    }


def make_mask(img_path: Path, session, lo: int = 100, hi: int = 200) -> I.Image:
    from rembg import remove
    im = I.open(img_path).convert("RGBA")
    m = remove(im, session=session, only_mask=True).convert("L").resize(im.size, I.Resampling.BICUBIC)
    return m.point(lambda v: round(255 * cl((v - lo) / (hi - lo))))


def main() -> int:
    ap = argparse.ArgumentParser(description="Windows native host cutout extractor (rembg + OpenCV).")
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("mode", choices=["heads", "body", "bust"])
    ap.add_argument("--t", type=float, nargs="+", default=[0.0])
    ap.add_argument("--dur", type=float, default=4.0)
    ap.add_argument("--keep", type=float, nargs=2, default=[0.0, 1.0])
    ap.add_argument("--force", action="store_true", help="Allow local rembg on bust clips > 5s")
    A = ap.parse_args()

    if A.mode == "bust" and A.dur > 5.0 and not A.force:
        sys.exit(
            f"[cutouts] Refusing local rembg bust matting for {A.dur}s (> 5.0s). "
            "Use Google Colab RVM/SAM 2 for >=5s clips or pass --force."
        )

    out_dir = Path(A.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    ff = ffmpeg()
    sc = "scale=1620:-2:flags=lanczos"

    try:
        if A.mode == "bust":
            subprocess.run([ff, "-v", "error", "-nostdin", "-ss", str(A.t[0]), "-t", str(A.dur),
                            "-i", A.src, "-vf", "fps=24," + sc, "-q:v", "2", str(tmp / "%05d.jpg")], check=True)
        else:
            for i, t in enumerate(A.t):
                subprocess.run([ff, "-v", "error", "-nostdin", "-ss", str(t), "-i", A.src,
                                "-frames:v", "1", "-vf", sc, "-q:v", "1", str(tmp / f"{i:05d}.jpg")], check=True)

        face_clf = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        eye_clf = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")
        fs = sorted(tmp.glob("*.jpg"))
        faces = {}
        for f in fs:
            det = detect_face_and_eyes(f, face_clf, eye_clf)
            if det:
                faces[f.stem] = det

        missing = [f.stem for f in fs if f.stem not in faces]
        if missing and A.mode != "bust":
            sys.exit(f"no face found at times {[A.t[int(m)] for m in missing]}")

        from rembg import new_session
        session = new_session("u2net_human_seg")

        if A.mode == "bust":
            ws = [faces[f.stem]["box"][0][2] if f.stem in faces else 0 for f in fs]
            md = float(np.median(ws))
            odd = [i for i, v in enumerate(ws) if v and abs(v / md - 1) > 0.3]
            if odd or md == 0 or ws.count(0) > len(ws) * 0.3:
                sys.exit(f"range is not one continuous host shot (frames {odd[:5]})")
            b = np.median([faces[f.stem]["box"][0] for f in fs if f.stem in faces], 0)
            x, y, w, h = b
            box = tuple(int(v) for v in (x + w / 2 - 1.6 * w, y - 0.75 * h, x + w / 2 + 1.6 * w, y + 2.9 * h))
            (out_dir / "bust").mkdir(exist_ok=True)
            for i, f in enumerate(fs):
                k = Enh.Contrast(I.open(f).convert("RGBA").crop(box)).enhance(1.05)
                k.putalpha(make_mask(f, session).crop(box))
                k.save(out_dir / "bust" / f"{i:05d}.png")
            print(len(fs), "frames in", out_dir / "bust")
            return 0

        for i, f in enumerate(fs):
            x, y, w, h = faces[f.stem]["box"][0]
            im = I.open(f).convert("RGB")
            m = make_mask(f, session)
            jaw = np.array(faces[f.stem]["contour"])
            jaw = jaw[np.argsort(jaw[:, 0])]
            name = f"{A.t[i]:06.2f}"
            if A.mode == "heads":
                c = jaw.mean(0)
                j2 = c + (jaw - c) * [1.05, 1.03]
                j2[:, 1] += 0.018 * w
                box = tuple(int(v) for v in (
                    max(0, x - 0.55 * w), max(0, y - 0.85 * h),
                    min(im.width, x + 1.55 * w), min(im.height, j2[:, 1].max() + 0.03 * w)
                ))
                lx, rx = j2[0], j2[-1]
                ear = 0.13 * w
                line = (
                    [(0, 0), (im.width, 0), (im.width, rx[1] - 0.25 * w),
                     (rx[0] + ear, rx[1] - 0.1 * w), (rx[0] + ear * 0.55, rx[1] + 0.1 * w)]
                    + [tuple(p) for p in j2[::-1]]
                    + [(lx[0] - ear * 0.55, lx[1] + 0.1 * w), (lx[0] - ear, lx[1] - 0.1 * w), (0, lx[1] - 0.25 * w)]
                )
                fl = I.new("L", im.size)
                D.Draw(fl).polygon(line, 255)
                m = Ch.multiply(m, fl.filter(FX.GaussianBlur(1.5))).filter(FX.GaussianBlur(w * 0.006))
                m = m.point(lambda v: round(255 * cl((v - 130) / 60)))
                k = Enh.Sharpness(Enh.Contrast(Enh.Color(im).enhance(1.14)).enhance(1.09)).enhance(1.5)
            else:
                chin = jaw[:, 1].max()
                aa = np.asarray(m)[int(chin):].max(0)
                cols = np.flatnonzero(aa > 60)
                ln = cols[-1] - cols[0] if len(cols) else im.width
                xx = np.arange(im.width)
                lo = (cols[0] if len(cols) else 0) + A.keep[0] * ln
                hi = (cols[0] if len(cols) else 0) + A.keep[1] * ln
                ramp = np.clip((xx - lo) / 3 + (0 if A.keep[0] else 9), 0, 1) * np.clip((hi - xx) / 3 + (0 if A.keep[1] < 1 else 9), 0, 1)
                m = Ch.multiply(m, I.fromarray(np.uint8(np.tile(ramp * 255, (im.height, 1)))))
                box = (0, max(0, int(chin - 0.06 * h)), im.width, im.height)
                k = im

            k = k.convert("RGBA")
            k.putalpha(m)
            k = k.crop(box)
            cb = k.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
            if cb:
                k = k.crop(cb)
            else:
                cb = (0, 0, k.width, k.height)

            info = PngInfo()
            if A.mode == "heads":
                el, er = [np.array(faces[f.stem][q]).mean(0) - [box[0] + cb[0], box[1] + cb[1]] for q in ("left", "right")]
                info.add_text("eyes", json.dumps([*((el + er) / 2), float(np.hypot(*(el - er)))]))
            p = out_dir / f'{"head" if A.mode == "heads" else "body"}_{name}.png'
            k.save(p, pnginfo=info)
            print(p, k.size)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
