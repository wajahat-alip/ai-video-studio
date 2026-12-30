"""Windows native Instagram comment slip generator (replaces macOS SFNS.ttf / Apple Color Emoji).

Usage:
    python comments.py comments.json out/slips
"""

import json
import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
import numpy as np
from PIL import Image as I, ImageDraw as D, ImageFont as F, ImageOps as Ops

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import poly, stroke, tornmask

CW = 1520
WIN_FONTS = Path(r"C:\Windows\Fonts")
SHARED_FONTS = Path(r"D:\Video_Studio\shared-assets\fonts")


def _pick_font(candidates: list[Path]) -> str:
    for p in candidates:
        if p.exists():
            return str(p)
    raise FileNotFoundError(f"No suitable Windows font found among: {candidates}")


@lru_cache(20)
def sf(px: int, weight: int):
    if weight >= 700:
        path = _pick_font([WIN_FONTS / "segoeuib.ttf", WIN_FONTS / "arialbd.ttf", SHARED_FONTS / "Poppins-ExtraBold.ttf"])
    elif weight >= 500:
        path = _pick_font([WIN_FONTS / "seguisb.ttf", WIN_FONTS / "segoeui.ttf", WIN_FONTS / "arial.ttf"])
    else:
        path = _pick_font([WIN_FONTS / "segoeui.ttf", WIN_FONTS / "arial.ttf"])
    return F.truetype(path, px)


def is_emoji(ch: str) -> bool:
    return ord(ch[0]) >= 0x1F000 or 0x2600 <= ord(ch[0]) <= 0x27BF


def units(s: str) -> list[str]:
    o = []
    for ch in s:
        if o and (ch in "\ufe0f\u200d" or 0x1F3FB <= ord(ch) <= 0x1F3FF or o[-1][-1] == "\u200d"):
            o[-1] += ch
        else:
            o.append(ch)
    return o


def width(s: str, f) -> float:
    return sum(f.size * 1.05 if is_emoji(u) else f.getlength(u) for u in units(s))


def draw_text_line(k: I.Image, x: float, y: float, s: str, f, c: str) -> float:
    d = D.Draw(k)
    emo_path = WIN_FONTS / "seguiemj.ttf"
    run = ""

    def flush(cx, text_run):
        if text_run:
            d.text((cx, y), text_run, font=f, fill=c)
            return cx + f.getlength(text_run)
        return cx

    for u in units(s):
        if is_emoji(u) and emo_path.exists():
            x = flush(x, run)
            run = ""
            try:
                ef = F.truetype(str(emo_path), f.size)
                d.text((x, y), u[0], font=ef, fill=c, embedded_color=True)
            except Exception:
                pass
            x += f.size * 1.05
        else:
            run += u
    return flush(x, run)


def wrap(s: str, f, w: float) -> list[str]:
    o = [""]
    for t in s.split(" "):
        if o[-1] and width(o[-1] + " " + t, f) > w:
            o.append(t)
        else:
            o[-1] = (o[-1] + " " + t).strip()
    return o


def slip(c: dict, j: int) -> I.Image:
    b, r, s = sf(54, 700), sf(38, 400), sf(58, 500)
    X, Y = 240, 62
    ls = wrap(c["text"], s, 1020)
    h = 330 + 72 * (len(ls) - 1)
    k = I.new("RGBA", (CW, h), "#e2ddd1")
    n = np.random.default_rng(j).normal(0, 2.2, (h, CW, 1))
    a = np.asarray(k).copy()
    a[..., :3] = np.clip(a[..., :3] + n, 0, 255)
    k = I.fromarray(a)
    av = Ops.fit(I.open(c["avatar"]).convert("RGB"), (268, 268))
    m = I.new("L", av.size)
    D.Draw(m).ellipse((0, 0, 267, 267), fill=255)
    k.paste(av.resize((134, 134), I.Resampling.LANCZOS), (68, Y + 4), m.resize((134, 134), I.Resampling.LANCZOS))
    x = draw_text_line(k, X, Y, c["name"], b, "#17181a") + 14
    if c.get("verified"):
        v = I.new("RGBA", (208, 208))
        poly(v, [(104 + 100 * [1, 0.93, 0.85, 0.93][i % 4] * sin(i * pi / 24),
                  104 + 100 * [1, 0.93, 0.85, 0.93][i % 4] * cos(i * pi / 24)) for i in range(48)], "#168dfa")
        D.Draw(v).line([(62, 106), (92, 134), (148, 74)], fill="white", width=19, joint="curve")
        k.alpha_composite(v.resize((52, 52), I.Resampling.LANCZOS), (round(x), Y + 8))
        x += 66
    draw_text_line(k, x + 4, Y + 12, c.get("age", ""), r, "#6d6a62")
    hl = c.get("highlight", "")
    if hl:
        assert hl in c["text"], f"highlight is not part of the comment: {hl}"
    for i, l in enumerate(ls):
        y = Y + 72 + 72 * i
        if hl and hl in l:
            x0 = X + width(l[:l.index(hl)], s)
            x1 = x0 + width(hl, s)
            q = I.new("RGBA", k.size, (255, 215, 47, 0))
            for o_y in (0, 24):
                stroke(q, np.linspace(x0 - 12, x1 + 12, 40), y + 23 + o_y + 2 * np.sin(np.linspace(0, 5, 40) + j), "#ffd72f", 36)
            q.putalpha(q.getchannel("A").point(lambda v: round(v * 0.75)))
            k.alpha_composite(q)
        draw_text_line(k, X, y, l, s, "#17181a")
    draw_text_line(k, X, h - 84, (c["likes"] + "      " if c.get("likes") else "") + "Reply", r, "#6d6a62")
    H2 = h // 2
    p = [(1386 + 27 * (16 * sin(t) ** 3) / 16, H2 - 27 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16)
         for t in np.linspace(0, 2 * pi, 80)]
    poly(k, p, "#ef354a") if c.get("liked") else D.Draw(k).line(p + p[:2], fill="#6d6a62", width=5)
    k.putalpha(tornmask(CW, h, 6, j + 5))
    return k


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage: python comments.py comments.json out_dir")
    src = Path(sys.argv[1]).resolve()
    o = Path(sys.argv[2])
    o.mkdir(parents=True, exist_ok=True)
    L = json.loads(src.read_text(encoding="utf-8"))
    ks = []
    for j, c in enumerate(L):
        c["avatar"] = str(src.parent / c["avatar"])
        ks.append(slip(c, j))
    top = max(k.height for k in ks)
    for j, k in enumerate(ks):
        z = I.new("RGBA", (CW, top))
        z.paste(k, (0, 0))
        z.save(o / f"{j:02d}.png")
    print(len(ks), "slips in", o)
