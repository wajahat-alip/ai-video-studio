"""Windows native paper-collage renderer & QA suite (replaces Unix fork & macOS faces.swift).

Usage:
    python render.py reel.json check | contrast | faces | sheet [--step N] | preview [--from F --to F] | layers
"""

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
from PIL import Image as I, ImageColor, ImageDraw as D

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenes import (
    ASSETS, FPS, SCENES, SIZE, TRANS, W,
    bbox, col, drawcaption, drawink, layout, plain, source, writer,
)


def main() -> int:
    ap = argparse.ArgumentParser(description="Windows native paper-collage reel renderer and QA tool.")
    ap.add_argument("reel")
    ap.add_argument("mode", choices=["check", "contrast", "faces", "sheet", "preview", "layers"])
    ap.add_argument("--step", type=int, default=12)
    ap.add_argument("--from", dest="a", type=int, default=0)
    ap.add_argument("--to", dest="b", type=int)
    ap.add_argument("--zones", action="store_true")
    ap.add_argument("--only")
    A = ap.parse_args()

    R = json.loads(Path(A.reel).read_text(encoding="utf-8"))
    os.chdir(Path(A.reel).resolve().parent)
    SC, CAP = R["scenes"], R.get("captions", [])
    END = SC[-1]["b"]
    OUT = Path(R.get("outdir", "out"))
    OUT.mkdir(exist_ok=True, parents=True)
    LIVE = {}

    def scene(i):
        if i not in LIVE:
            s = dict(SC[i], _a=SC[i]["a"])
            LIVE[i] = SCENES[s["type"]](s, s["b"] - s["a"])
        return LIVE[i]

    def picture(n):
        i = next(j for j, s in enumerate(SC) if s["a"] <= n < s["b"])
        s = SC[i]
        k = scene(i)(n - s["a"])
        t = s.get("in")
        if t and i:
            fn, L = TRANS[t["type"]]
            L = t.get("len", L)
            if n - s["a"] < L:
                k = fn(scene(i - 1)(n - SC[i - 1]["a"]), k, (n - s["a"] + 1) / L, n, t)
            if t.get("keep") and n - s["a"] < L:
                f = scene(i).front(n - s["a"])
                k.paste(f, (0, 0), f)
        return k

    def dress(k, n):
        for c in CAP:
            if c["a"] <= n < c["b"]:
                drawink(k, c, n)
                drawcaption(k, c)
        return k

    @lru_cache(1)
    def zone():
        return np.asarray(I.open(R.get("safezone", ASSETS / "safezone.png")).convert("RGBA").resize(SIZE).getchannel("A")) > 30

    def check():
        bad = []
        p = 0
        for i, s in enumerate(SC):
            if s["a"] != p:
                bad.append(f'scene {i} {s["type"]} starts at {s["a"]}, previous ends at {p}')
            if s["b"] - s["a"] < 12:
                bad.append(f'scene {i} is only {s["b"] - s["a"]} frames')
            if s["type"] not in SCENES:
                bad.append(f'unknown scene type {s["type"]}')
            p = s["b"]
        q = 0
        for c in CAP:
            nm = (c.get("live") or c["lead"] + " / " + c["accent"]).replace("\n", " ")
            if c["a"] < q:
                bad.append(f"caption overlaps the previous one: {nm}")
            if c["a"] - q > (8 if any(s.get("in") and 0 <= c["a"] - s["a"] < 16 for s in SC) else 3) and not any(
                s["type"] in ("comments", "clip") and s["a"] < c["a"] and s["b"] > q for s in SC
            ):
                bad.append(f'{c["a"] - q} frames without text before: {nm}')
            if c["b"] - c["a"] < 18:
                bad.append(f"caption shorter than 18 frames: {nm}")
            q = c["b"]
            if c.get("mark"):
                k = I.new("RGBA", SIZE)
                drawink(k, c, c["a"] + 40)
                m = (np.asarray(k.getchannel("A")) > 60) & zone()
                if m.sum() > 40:
                    bad.append(f'{c["mark"]["kind"]} leaves the safe zone at "{nm}"')
            for l in layout(c):
                x0, y0, x1, y1 = map(int, bbox(l))
                z = zone()[max(0, y0):y1, max(0, x0):x1]
                if x0 < 0 or x1 > W or z.any():
                    bad.append(f'outside the safe zone: "{l["text"]}" x {x0}-{x1} y {y0}-{y1}')
        if R.get("words"):
            import difflib
            import re
            norm = lambda t: re.sub("[^a-z0-9]", "", t.lower())
            sp = [(norm(w), x * FPS) for x, _, w in json.loads(Path(R["words"]).read_text(encoding="utf-8"))]
            cw = [
                (norm(w), j, k)
                for j, c in enumerate(CAP)
                for k, w in enumerate((c.get("live") or c["lead"] + " " + c["accent"]).split())
            ]
            hit = {}
            for b in difflib.SequenceMatcher(None, [w[0] for w in cw], [w[0] for w in sp], autojunk=False).get_matching_blocks():
                for z in range(b.size):
                    hit[b.a + z] = b.b + z
            for i, (w, j, k) in enumerate(cw):
                if k == 0 and i in hit and not -10 <= CAP[j]["a"] - sp[hit[i]][1] <= 8:
                    txt = (CAP[j].get("live") or CAP[j]["lead"]).replace("\n", " ")
                    bad.append(f'caption "{txt}" at {CAP[j]["a"]}, spoken at {sp[hit[i]][1]:.0f}')
        else:
            bad.append('no "words" file: caption timing is not checked against the voice')
        print("\n".join("X " + b for b in bad) or f"OK: {len(SC)} scenes, {len(CAP)} captions, {END} frames ({END / FPS:.2f} s), safe zone clean")
        return not bad

    if A.mode == "check":
        return 0 if check() else 1

    B1 = min(A.b or END, END)
    JOBS = max(1, min(6, (os.cpu_count() or 2) // 2))

    def warm(a, b):
        for i, s in enumerate(SC):
            if s["b"] > a and s["a"] < b:
                scene(i)
                if s.get("in") and i:
                    scene(i - 1)

    def many(fn, ns):
        ns = list(ns)
        warm(min(ns), max(ns) + 1)
        zone()
        with ThreadPoolExecutor(max_workers=JOBS) as ex:
            yield from ex.map(fn, ns)

    def lum(v):
        v = np.asarray(v, float) / 255.0
        v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
        return v @ [0.2126, 0.7152, 0.0722]

    if A.mode == "contrast":
        warm(0, END)
        q = [(j, n) for j, c in enumerate(CAP) for n in sorted({c["a"], c["a"] + 4, (c["a"] + c["b"]) // 2, c["b"] - 1})]
        bad = 0
        for j, n in q:
            k = np.asarray(picture(n))
            w_min = 9.0
            for l in layout(CAP[j]):
                x0, y0, x1, y1 = [int(max(0, v)) for v in bbox(l)]
                t = lum(ImageColor.getrgb(col(l["color"])))
                g = lum(k[y0:y1, x0:x1].reshape(-1, 3)) * (0.55 if l["soft"] else 1.0)
                w_min = min(w_min, float(np.percentile((np.maximum(g, t) + 0.05) / (np.minimum(g, t) + 0.05), 15)))
            if w_min < 3.0:
                bad += 1
                txt = (CAP[j].get("live") or CAP[j]["accent"]).replace("\n", " ")
                print(f'X frame {n}: "{txt}" contrast {w_min:.1f}')
        print("OK: every caption reads" if not bad else f"{bad} weak contrast spots")
        return 1 if bad else 0

    if A.mode == "faces":
        PERSON = ("red_carpet", "question", "drive", "host", "paper", "clip")
        face_clf = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        warm(0, END)
        w_map = {}
        for n in range(0, END, 2):
            small = np.asarray(picture(n).resize((540, 960), I.Resampling.LANCZOS))
            gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
            dets = face_clf.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
            if len(dets):
                best = max(dets, key=lambda b: int(b[2]) * int(b[3]))
                w_map[n] = (float(best[2]) / 540.0) * W
        bad = 0
        prev = None
        for i, s in enumerate(SC):
            t = s.get("in")
            lead = t.get("len", TRANS[t["type"]][1]) if t and i and not t.get("keep") else 0
            ns = [n for n in sorted(w_map) if s["a"] + lead <= n < s["b"] and w_map[n] > 60]
            if s["type"] not in PERSON:
                continue
            if len(ns) < 6:
                prev = None
                print(f'  {i:02d} {s["type"]}: no steady face')
                continue
            v = [float(np.median([w_map[m] for m in ns if abs(m - n) <= 4])) for n in ns]
            q = [(max(a, b) / min(a, b), n, m) for n, a in zip(ns, v) for m, b in zip(ns, v) if 0 < m - n <= 24]
            r, n1, m1 = max(q)
            lim = 1.35 if s["type"] == "clip" else 1.15
            flag = r > lim
            bad += int(flag)
            print(f'{"X" if flag else " "} {i:02d} {s["type"]}: face {min(v):.0f}-{max(v):.0f} px, fastest change x{r:.2f} at {n1}-{m1}')
            if prev and prev[1] == s["a"] and s["type"] != "clip" and prev[2] != "clip":
                rc = max(v[0], prev[0]) / min(v[0], prev[0])
                if 1.12 < rc < 1.6:
                    bad += 1
                    print(f'X cut at {s["a"]}: face {prev[0]:.0f} -> {v[0]:.0f} px (x{rc:.2f})')
            prev = (v[-1], s["b"], s["type"])
        print("OK: face holds its size" if not bad else f"{bad} face-size issues to fix")
        return 1 if bad else 0

    if A.mode == "sheet":
        def thumb(n):
            k = dress(picture(n), n)
            if A.zones:
                k.paste(plain("#ff0055"), mask=I.fromarray(np.uint8(zone() * 70)))
            k = k.resize((216, 384), I.Resampling.LANCZOS)
            D.Draw(k).text((6, 4), str(n), fill="white", stroke_width=2, stroke_fill="black")
            return k

        ns = list(range(A.a, B1, A.step))
        cols = 10
        z = I.new("RGB", (cols * 216, -(-len(ns) // cols) * 384))
        for j, k in enumerate(many(thumb, ns)):
            z.paste(k, (j % cols * 216, j // cols * 384))
        z.save(OUT / "sheet.jpg", quality=92)
        print(OUT / "sheet.jpg")
        return 0

    if A.mode == "preview":
        p = writer(OUT / "preview.mp4", audio=R.get("voice"), start=A.a / FPS + R.get("voice_start", 0), h264=True)
        for k in many(lambda n: dress(picture(n), n).tobytes(), range(A.a, B1)):
            p.stdin.write(k)
        p.stdin.close()
        assert p.wait() == 0
        print(OUT / "preview.mp4", B1 - A.a, "frames")
        return 0

    if A.mode == "layers":
        for i, s in enumerate(SC):
            if s["type"] in ("host", "clip") and not s.get("in"):
                continue
            if A.only and A.only != s.get("id"):
                continue
            f = OUT / f'{i:02d} - {s.get("id", s["type"])}.mov'
            p = writer(f)
            for k in many(lambda n: picture(n).tobytes(), range(s["a"], s["b"])):
                p.stdin.write(k)
            p.stdin.close()
            assert p.wait() == 0
            print(f, s["b"] - s["a"], flush=True)
        if any(c.get("mark") for c in CAP) and not A.only:
            p = writer(OUT / "ink.mov", alpha=True)
            for n in range(END):
                k = I.new("RGBA", SIZE)
                for c in CAP:
                    if c["a"] <= n < c["b"]:
                        drawink(k, c, n)
                p.stdin.write(k.tobytes())
            p.stdin.close()
            assert p.wait() == 0
            print(OUT / "ink.mov", END)
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
