"""Windows native clip optical-flow smoothing & camera trajectory smoothing (replaces macOS smooth.swift).

Modes:
  clip  -> Repairs stuttery AI-generated clips or converts frame rate cleanly via FFmpeg minterpolate.
  track -> Smooths noisy face/camera JSON trajectories via Savitzky-Golay or EMA filtering.

Usage:
    python win_smooth.py clip raw_ai.mp4 smooth.mp4 --fps 30
    python win_smooth.py track faces.json faces_smooth.json --method savgol --window 11
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
import numpy as np


def cmd_clip(inp: Path, out: Path, fps: float, crf: int) -> int:
    ff = shutil.which("ffmpeg")
    if not ff:
        sys.exit("ffmpeg not found on PATH")
    if not inp.exists():
        sys.exit(f"Input clip not found: {inp}")
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    cmd = [
        ff, "-y", "-i", str(inp),
        "-vf", vf,
        "-c:v", "libx264", "-crf", str(crf), "-preset", "medium",
        "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
        str(out),
    ]
    subprocess.run(cmd, check=True)
    print(f"[win_smooth] Interpolated clip -> {out} ({fps} fps)")
    return 0


def ema_smooth(arr: np.ndarray, alpha: float) -> np.ndarray:
    out = arr.copy().astype(float)
    for i in range(1, len(out)):
        out[i] = alpha * out[i] + (1.0 - alpha) * out[i - 1]
    return out


def cmd_track(inp: Path, out: Path, method: str, window: int, alpha: float) -> int:
    data = json.loads(inp.read_text(encoding="utf-8"))
    keys = sorted(data.keys())
    if len(keys) < 5:
        out.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(f"[win_smooth] Too few frames ({len(keys)}) to smooth; copied unchanged -> {out}")
        return 0

    arr = np.array([data[k]["norm"] for k in keys], dtype=float)
    if method == "savgol":
        from scipy.signal import savgol_filter
        w = min(window, len(keys) if len(keys) % 2 == 1 else len(keys) - 1)
        w = max(5, w if w % 2 == 1 else w - 1)
        smoothed = np.column_stack([savgol_filter(arr[:, c], w, polyorder=2) for c in range(arr.shape[1])])
    else:
        smoothed = np.column_stack([ema_smooth(arr[:, c], alpha) for c in range(arr.shape[1])])

    for k, row in zip(keys, smoothed):
        data[k]["norm_smooth"] = [round(float(v), 5) for v in row]

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"[win_smooth] Smoothed {len(keys)} frames ({method}) -> {out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Windows native optical-flow clip repair & camera path smoothing.")
    sub = ap.add_subparsers(dest="mode", required=True)

    p_clip = sub.add_parser("clip", help="Optical-flow frame interpolation via FFmpeg minterpolate")
    p_clip.add_argument("input", type=Path)
    p_clip.add_argument("output", type=Path)
    p_clip.add_argument("--fps", type=float, default=30.0)
    p_clip.add_argument("--crf", type=int, default=18)

    p_track = sub.add_parser("track", help="Smooth face/camera tracking JSON via Savitzky-Golay or EMA")
    p_track.add_argument("input", type=Path)
    p_track.add_argument("output", type=Path)
    p_track.add_argument("--method", choices=["savgol", "ema"], default="savgol")
    p_track.add_argument("--window", type=int, default=11)
    p_track.add_argument("--alpha", type=float, default=0.25)

    args = ap.parse_args()
    if args.mode == "clip":
        return cmd_clip(args.input, args.output, args.fps, args.crf)
    return cmd_track(args.input, args.output, args.method, args.window, args.alpha)


if __name__ == "__main__":
    raise SystemExit(main())
