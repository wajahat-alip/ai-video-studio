"""Windows native word-level transcription & audio-onset alignment (replaces macOS words.swift).

Uses faster-whisper (D:\\Video_Studio\\.venv) + ffmpeg RMS onset refinement so word start
times land on actual speech energy instead of leading silence.

Usage:
    D:\\Video_Studio\\.venv\\Scripts\\python.exe whisper_words.py voice.wav words.json --lang en
    D:\\Video_Studio\\.venv\\Scripts\\python.exe whisper_words.py voice.wav words.json --format list
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
import numpy as np


def refine_onsets(wav_path: Path, words: list[dict]) -> list[dict]:
    """Shift word starts past leading silence (ported from motion-skill words.py)."""
    ff = shutil.which("ffmpeg")
    if not ff:
        return words
    cmd = [
        ff, "-v", "error", "-nostdin", "-i", str(wav_path),
        "-ac", "1", "-ar", "9600", "-af", "highpass=f=150", "-f", "s16le", "-"
    ]
    pcm = subprocess.run(cmd, capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype="<i2").astype(float)
    if len(audio) < 400:
        return words

    # 200 samples @ 9600 Hz = 48 frames/sec (~20.8 ms/bin)
    energy = np.array([
        20.0 * np.log10(np.sqrt((audio[i:i + 200] ** 2).mean()) + 1.0)
        for i in range(0, len(audio) - 200, 200)
    ])
    thresh = (np.percentile(energy, 10) + np.percentile(energy, 70)) / 2.0 - 4.0
    quiet = energy < thresh

    moved = 0
    refined = []
    for item in words:
        s, t, w = float(item["a"]), float(item["b"]), item["w"]
        i, j = int(s * 48), min(len(energy), int(t * 48) + 3)
        run = 0
        onset = None
        for k in range(max(0, i), j):
            if quiet[k]:
                run += 1
            else:
                if run >= 4:
                    onset = k
                run = 0
        if onset is not None and (onset / 48.0) - s > 0.06:
            s = onset / 48.0
            moved += 1
        refined.append({"w": w, "a": round(s, 3), "b": round(max(t, s + 0.04), 3)})
    print(f"[whisper_words] Refined {moved} word start(s) past leading silence.")
    return refined


def main() -> int:
    ap = argparse.ArgumentParser(description="Word-level transcription with faster-whisper + onset refinement.")
    ap.add_argument("audio", type=Path, help="Input audio/video file (clean voice WAV/MP3/MP4)")
    ap.add_argument("out", type=Path, help="Output JSON path")
    ap.add_argument("--lang", default=None, help="Language code, e.g. en, hi, ru (auto-detect if omitted)")
    ap.add_argument("--model", default="base", help="faster-whisper model size (tiny, base, small, medium, large-v3)")
    ap.add_argument("--format", choices=["dict", "list"], default="dict",
                    help="'dict' -> [{w,a,b}] (talking-short); 'list' -> [[start,end,word]] (collage)")
    ap.add_argument("--no-refine", action="store_true", help="Skip RMS onset silence trimming")
    args = ap.parse_args()

    if not args.audio.exists():
        sys.exit(f"Input file not found: {args.audio}")

    from faster_whisper import WhisperModel

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(args.audio), language=args.lang, word_timestamps=True)
    words = []
    for seg in segments:
        for w in (seg.words or []):
            tok = (w.word or "").strip()
            if tok:
                words.append({"w": tok, "a": round(float(w.start), 3), "b": round(float(w.end), 3)})

    if not args.no_refine:
        words = refine_onsets(args.audio, words)

    payload = [[w["a"], w["b"], w["w"]] for w in words] if args.format == "list" else words
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[whisper_words] Wrote {len(words)} words ({info.language}) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
