"""Windows native face detection & person cutout masks (replaces macOS people.swift / faces.swift).

Uses OpenCV Haar cascades for fast CPU face/eye detection and rembg for person alpha masks.
Hybrid Hardware Guardrail: refuses local rembg batch matting over --max-frames (default 150, ~5s@30fps)
unless --force is passed, steering long clips to Google Colab RVM/SAM 2.

Usage:
    python win_faces_cutouts.py heads frames_dir/ faces.json
    python win_faces_cutouts.py masks frames_dir/ masks_dir/ [--max-frames 150]
"""

import argparse
import json
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image


def detect_largest_face(img_bgr: np.ndarray, face_clf, eye_clf) -> dict | None:
    h, w = img_bgr.shape[:2]
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    faces = face_clf.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(48, 48))
    if len(faces) == 0:
        return None
    fx, fy, fw, fh = max(faces, key=lambda b: int(b[2]) * int(b[3]))
    # Detect eyes inside upper half of face box
    roi = gray[fy:fy + int(fh * 0.65), fx:fx + fw]
    eyes = eye_clf.detectMultiScale(roi, scaleFactor=1.1, minNeighbors=4, minSize=(14, 14))
    eye_pts = sorted([(fx + int(ex + ew / 2), fy + int(ey + eh / 2)) for ex, ey, ew, eh in eyes], key=lambda p: p[0])
    if len(eye_pts) >= 2:
        left_eye, right_eye = eye_pts[0], eye_pts[-1]
    else:
        left_eye = (int(fx + fw * 0.33), int(fy + fh * 0.38))
        right_eye = (int(fx + fw * 0.67), int(fy + fh * 0.38))
    return {
        "norm": [round((fx + fw / 2) / w, 5), round((fy + fh / 2) / h, 5), round(fw / w, 5)],
        "box": [int(fx), int(fy), int(fw), int(fh)],
        "left_eye": list(left_eye),
        "right_eye": list(right_eye),
    }


def cmd_heads(frames_dir: Path, out_json: Path) -> int:
    face_clf = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    eye_clf = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")
    files = sorted([p for p in frames_dir.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")])
    results = {}
    for p in files:
        img = cv2.imread(str(p))
        if img is None:
            continue
        info = detect_largest_face(img, face_clf, eye_clf)
        if info:
            results[p.stem] = info
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"[win_faces_cutouts] Detected faces in {len(results)}/{len(files)} frames -> {out_json}")
    return 0


def cmd_masks(frames_dir: Path, out_dir: Path, max_frames: int, force: bool) -> int:
    files = sorted([p for p in frames_dir.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")])
    if len(files) > max_frames and not force:
        sys.exit(
            f"[win_faces_cutouts] Refusing local rembg on {len(files)} frames (> {max_frames}). "
            "Per Hybrid Hardware Rule, offload >=5s video matting to Google Colab (RVM/SAM 2) "
            "or pass --force to override."
        )
    from rembg import remove, new_session

    session = new_session("u2net_human_seg")
    out_dir.mkdir(parents=True, exist_ok=True)
    for p in files:
        im = Image.open(p).convert("RGBA")
        mask = remove(im, session=session, only_mask=True)
        mask.save(out_dir / f"{p.stem}.png")
    print(f"[win_faces_cutouts] Generated {len(files)} alpha masks -> {out_dir}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Windows native face tracking and person alpha masks.")
    sub = ap.add_subparsers(dest="mode", required=True)

    p_heads = sub.add_parser("heads", help="Detect largest face + eye coordinates per frame")
    p_heads.add_argument("frames_dir", type=Path)
    p_heads.add_argument("out_json", type=Path)

    p_masks = sub.add_parser("masks", help="Generate grayscale person alpha masks via rembg")
    p_masks.add_argument("frames_dir", type=Path)
    p_masks.add_argument("out_dir", type=Path)
    p_masks.add_argument("--max-frames", type=int, default=150)
    p_masks.add_argument("--force", action="store_true")

    args = ap.parse_args()
    if args.mode == "heads":
        return cmd_heads(args.frames_dir, args.out_json)
    return cmd_masks(args.frames_dir, args.out_dir, args.max_frames, args.force)


if __name__ == "__main__":
    raise SystemExit(main())
