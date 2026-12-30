"""Collage motion kit: paper grounds, cut-outs, bursts, ink, captions, clips. 1080x1920, 24 fps."""
import os, sys, math, json, hashlib, subprocess, shutil
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image as I, ImageDraw as D, ImageFont as F, ImageFilter as FX, ImageOps as Ops, ImageEnhance as Enh, ImageChops as Ch
from math import sin, cos, pi

W, H, FPS = 1080, 1920, 24
SIZE = (W, H)
ASSETS = Path(__file__).resolve().parent.parent / 'assets'
CACHE = Path(os.environ.get('REEL_CACHE', 'cache'))
# The whole reel lives on these. Do not add colours.
BONE, SAND, LEMON, BLUE, RED, INK = '#fffbe7', '#f5f1de', '#e6fa4b', '#2649c1', '#bb102c', '#151514'
BLUE2, RED2, INKRED = '#1e38a7', '#c81c35', '#dc1828'
COL = dict(bone=BONE, sand=SAND, lemon=LEMON, blue=BLUE, red=RED, ink=INK, black=INK, white=BONE, inkred=INKRED)
def col(c): return COL.get(c, c)

def ffmpeg():
    for c in [os.environ.get('FFMPEG'), shutil.which('ffmpeg'), str(Path.home() / '.claude/tools/bin/ffmpeg')]:
        if c and Path(c).exists(): return c
    sys.exit('ffmpeg not found: set FFMPEG=/path/to/ffmpeg')

# ---------- timing ----------
def cl(v): return min(1., max(0., v))
def glide(t, a, b):
    """Smootherstep a->b: camera, exits, anything that both starts and stops."""
    u = cl((t - a) / (b - a)); return u ** 3 * (10 + u * (6 * u - 15))
def out(t, a, b, p=3.4):
    """Hard ease-out: entrances. Most of the way in a third of the time, then a long settle."""
    return 1 - (1 - cl((t - a) / (b - a))) ** p
def held(t, fps=15):
    """Puppet clock: drawn and cut-out things step at 15 a second while the camera runs at 24."""
    return math.floor(t * fps / FPS + 1e-6) * FPS / fps

# ---------- pixels ----------
@lru_cache(8)
def _noise(scale, seed):
    r = np.random.default_rng(seed).standard_normal((H // scale + 1, W // scale + 1)).astype('float32')
    return np.asarray(I.fromarray(r).resize(SIZE, I.Resampling.BICUBIC))
@lru_cache(2)
def _grain(k):
    y, x = np.ogrid[:H, :W]
    v = 4.5 * _noise(1, 39) + 2.65 * _noise(3, 44) + 1.4 * _noise(11, 27) + 1.25 * _noise(42, 9) + 2.2 * _noise(185, 71)
    v = 1.14 * (v + np.sin(y * 1.82) * 4) + 3.7 * np.sin(.75 * x + .26 * y) + 3.8 * np.sin(-.45 * x + .84 * y) + 2.3 * np.cos(x * .12)
    v = v + 2.65 * _noise(2, 87 + k)
    return I.fromarray(np.uint8(np.clip(128 + v, 0, 255))).convert('RGB')
def grain(img, n):
    """Woven paper print over graphic scenes only; never on live footage of the host."""
    s = n // 4
    return Ch.add(img, Ch.offset(_grain(s % 2), 5 * (s % 4), 3 * (n // 5 % 4)), 1, -128)
def plain(c): return I.new('RGB', SIZE, col(c))
def polymask(pts):
    m = I.new('L', (W * 2, H * 2)); D.Draw(m).polygon([(x * 2, y * 2) for x, y in pts], 255)
    return m.resize(SIZE, I.Resampling.BOX)
def poly(bg, pts, c):
    xs, ys = zip(*pts)
    x0, y0, x1, y1 = max(0, int(min(xs)) - 1), max(0, int(min(ys)) - 1), min(bg.width, int(max(xs)) + 2), min(bg.height, int(max(ys)) + 2)
    if x1 <= x0 or y1 <= y0: return
    m = I.new('L', ((x1 - x0) * 2, (y1 - y0) * 2))
    D.Draw(m).polygon([((x - x0) * 2, (y - y0) * 2) for x, y in pts], 255)
    m = m.resize((x1 - x0, y1 - y0), I.Resampling.BOX)
    bg.paste(I.new(bg.mode, m.size, col(c)), (x0, y0), m)
def rays(x, y, r, n, ang=0, ratio=.71, sy=1):
    return [(x + r * (ratio if i % 2 else 1) * cos(pi * i / n + ang), y + sy * r * (ratio if i % 2 else 1) * sin(pi * i / n + ang)) for i in range(2 * n)]
def burst(bg, x, y, r, c, n=14, ang=0, ratio=.71, sy=1):
    if r > 2: poly(bg, rays(x, y, r, n, ang, ratio, sy), c)
def rimburst(bg, x, y, r, ang=0, n=14):
    """The signature: red burst with a lemon rim, behind a black-and-white cut-out."""
    burst(bg, x, y, r, LEMON, n, ang + .018, .715); burst(bg, x, y, .9 * r, RED, n, ang, .71)
def sparkle(bg, x, y, r, ang=0):
    if r > 3: burst(bg, x, y, r * 1.14, INK, 4, ang, .19, 1.2); burst(bg, x, y, r, BONE, 4, ang, .19, 1.2)
def put(bg, k, x, y, w=None, rot=0, op=1.):
    """Paste centred at x,y (sub-pixel), resized to width w."""
    if op < .01 or (w is not None and w < 2): return
    k = k.convert('RGBA')
    if w is not None and abs(w - k.width) > .5: k = k.resize((max(1, round(w)), max(1, round(k.height * w / k.width))), I.Resampling.LANCZOS)
    if abs(rot) > .02: k = k.rotate(rot, I.Resampling.BICUBIC, expand=True)
    l, t = x - k.width / 2, y - k.height / 2; li, ti = math.floor(l), math.floor(t)
    q = I.new('RGBA', (k.width + 1, k.height + 1)); q.paste(k, (0, 0))
    q = q.convert('RGBa').transform(q.size, I.Transform.AFFINE, (1, 0, li - l, 0, 1, ti - t), I.Resampling.BILINEAR).convert('RGBA')
    a = q.getchannel('A')
    if op < 1: a = a.point(lambda v: round(v * op))
    bg.paste(q.convert(bg.mode) if bg.mode == 'RGB' else q, (li, ti), a)
def shadow(k, dx=6, dy=13, blur=9, strength=.4):
    p = round(blur * 2 + max(dx, dy)); s = I.new('RGBA', (k.width + 2 * p, k.height + 2 * p), (21, 10, 26, 0))
    a = I.new('L', s.size); a.paste(k.getchannel('A'), (p + dx, p + dy))
    s.putalpha(a.filter(FX.GaussianBlur(blur)).point(lambda i: round(i * strength))); s.alpha_composite(k, (p, p)); return s
def paperedge(k, w=6, c=BONE):
    """Thin cut-paper rim round a cut-out."""
    k = Ops.expand(k.convert('RGBA'), w + 3, (0, 0, 0, 0)); a = k.getchannel('A').point(lambda v: 255 if v > 110 else 0)
    m = a.filter(FX.MaxFilter(2 * w + 1)).filter(FX.GaussianBlur(.8)); z = I.new('RGBA', k.size, col(c)); z.putalpha(m); z.alpha_composite(k); return z
@lru_cache(64)
def tornmask(w, h, rough=7, seed=1):
    rng = np.random.default_rng(seed); ps = []
    for side in range(4):
        L = w if side % 2 == 0 else h; t = np.arange(L); v = np.zeros(L)
        for sc, am in [(132, .53), (38, .31), (9, .22), (3, .13), (1, .09)]:
            s = np.arange(0, L + sc, sc); v += np.interp(t, s, rng.standard_normal(len(s))) * am
        v = np.clip((v + 1.7) * rough, 0, min(w, h) * .24)
        ps += [list(zip(t, v)), list(zip(w - v, t)), list(zip(w - t, h - v)), list(zip(v, h - t))][side]
    m = I.new('L', (w, h)); D.Draw(m).polygon([(float(a), float(b)) for a, b in ps], 255); return m
def mono(k, keepred=False):
    """Warm archive black and white. keepred leaves red clothing in colour."""
    a = k.getchannel('A') if k.mode == 'RGBA' else None; rgb = k.convert('RGB')
    m = Enh.Contrast(Ops.colorize(Ops.autocontrast(rgb.convert('L'), cutoff=.25), '#151315', '#fffaf4')).enhance(1.1)
    if keepred:
        r, g, b = rgb.split(); m.paste(Enh.Color(rgb).enhance(.85), mask=Ch.subtract(r, Ch.lighter(g, b)).point(lambda i: round(255 * cl((i - 54) / 55))))
    if a: m.putalpha(a)
    return m
def zoom(img, z, x=540, y=960):
    return img if abs(z - 1) < 1e-4 else img.transform(img.size, I.Transform.AFFINE, (1 / z, 0, x - x / z, 0, 1 / z, y - y / z), I.Resampling.BICUBIC)
@lru_cache(40)
def asset(name): return I.open(Path(name) if Path(name).exists() else ASSETS / name).convert('RGBA')
@lru_cache(8)
def prop(name):
    box = dict(car=(0, 110, 940, 473), projector=(956, 0, 1536, 515), typewriter=(0, 515, 762, 1024), phone=(766, 515, 1536, 1024)).get(name)
    k = asset('Props.png').crop(box) if box else asset(name)
    return k.crop(k.getchannel('A').point(lambda v: 255 if v > 48 else 0).getbbox())
@lru_cache(60)
def camera(j):
    """Super-8 camera turntable, 0..53 is one full turn."""
    k = asset(f'spin/{int(j) % 54}.png'); z = Ops.colorize(k.convert('L'), '#160c29', '#fffaf0'); z = I.blend(z, k.convert('RGB'), .24); z.putalpha(k.getchannel('A'))
    return shadow(paperedge(z, 14), 10, 14, 11, .39)

# ---------- footage ----------
class Clip:
    """Random-access footage at 24 fps, cover-cropped to w x h. Frames are cached as JPEG."""
    def __init__(s, path, w=W, h=H, start=0., dur=8., fx=.5, fy=.5):
        s.size = (w, h); w += w % 2; h += h % 2   # yuv420 needs even sizes; the odd pixel is cropped on read
        s.path = str(path); assert Path(path).exists(), f'missing clip: {path}'
        key = hashlib.md5(f'{Path(path).resolve()}{os.path.getmtime(path)}{w}{h}{start}{dur}{fx}{fy}'.encode()).hexdigest()[:14]
        s.dir = CACHE / key
        if not (s.dir / 'ok').exists():
            tmp = s.dir.with_name(f'{key}.{os.getpid()}'); tmp.mkdir(parents=True, exist_ok=True)
            vf = f'fps=24,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-{w})*{fx}:(ih-{h})*{fy}'
            subprocess.run([ffmpeg(), '-v', 'error', '-y', '-nostdin', '-ss', str(start), '-t', str(dur), '-i', s.path, '-an', '-vf', vf, '-q:v', '2', str(tmp / '%05d.jpg')], check=True)
            (tmp / 'ok').touch()
            try: tmp.rename(s.dir)
            except OSError: shutil.rmtree(tmp)      # another process finished the same clip first
        s.n = len(list(s.dir.glob('*.jpg'))); assert s.n, f'no frames read from {path} at {start}s'
    def __call__(s, n): return _jpg(str(s.dir / f'{min(s.n, max(1, int(round(n)) + 1)):05d}.jpg')).crop((0, 0, *s.size))
@lru_cache(48)
def _jpg(p): return I.open(p).convert('RGB')
def source(p, w=W, h=H, dur=8.):
    """A clip given as "file" or {"src","start","fx","fy","speed"}; a still image also works."""
    p = {'src': p} if isinstance(p, str) else p
    if Path(p['src']).suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp'):
        k = Ops.fit(I.open(p['src']).convert('RGB'), (w, h), I.Resampling.LANCZOS, centering=(p.get('fx', .5), p.get('fy', .5))); return lambda n: k.copy()
    v = p.get('speed', 1.); c = Clip(p['src'], w, h, p.get('start', 0.), dur * max(1, v) + .3, p.get('fx', .5), p.get('fy', .5)); return lambda n: c(n * v)
def card(pic, border=17, foot=50, seed=3):
    """Photo print with a torn bone border and a deeper foot."""
    w, h = pic.width + 2 * border, pic.height + border + foot; k = I.new('RGBA', (w, h), BONE); k.paste(pic, (border, border)); k.putalpha(tornmask(w, h, 2, seed)); return shadow(k, 6, 17, 14, .48)
def filmstrip(pics):
    k = I.new('RGBA', (254 * len(pics) + 10, 275), INK); d = D.Draw(k)
    for i in range(k.width // 46 + 1):
        for y in (8, 248): d.rounded_rectangle((i * 46, y, i * 46 + 28, y + 18), 4, fill=BONE)
    for j, p in enumerate(pics): k.paste(Ops.fit(p.convert('RGB'), (241, 202)), (9 + 254 * j, 36))
    return k

# ---------- hand-drawn ink ----------
def stroke(bg, x, y, c, w, amt=1.):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if amt <= 0: return
    L = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    if L[-1] < 2: return
    t = np.linspace(0, min(amt, 1) * L[-1], max(3, round(L[-1] * min(amt, 1) / 2))); u, v = np.interp(t, L, x), np.interp(t, L, y)
    rot = np.arctan2(np.gradient(v), np.gradient(u)); wd = (.5 + .048 * np.sin(.079 * t) + .046 * np.cos(.026 * t)) * w * np.clip(np.minimum(t, t[-1] - t) / 11, .3, 1)
    dx, dy = wd * np.sin(rot), wd * np.cos(rot); poly(bg, list(zip(np.r_[u + dx, (u - dx)[::-1]], np.r_[v - dy, (v + dy)[::-1]])), c)
def bez(pts):
    t = np.linspace(0, 1, 60)[:, None]; p = np.array(pts, float)
    return np.vstack([(1 - t) ** 3 * p[i] + 3 * t * (1 - t) ** 2 * p[i + 1] + 3 * t * t * (1 - t) * p[i + 2] + t ** 3 * p[i + 3] for i in range(0, len(p) - 1, 3)])
def trace(bg, pts, c, w, amt=1.): p = bez(pts); stroke(bg, p[:, 0], p[:, 1], c, w, amt)
def pencilstar(bg, x, y, r, ang=0, amt=1., c=BLUE, w=8):
    if r < 5: return
    a = np.arange(11) * pi / 5 + ang; d = r * np.where(np.arange(11) % 2 == 0, 1, .425); stroke(bg, x + d * np.cos(a), y + d * np.sin(a), c, w, amt)
def ink_under(bg, x, y, w, t, c):
    t = held(t); trace(bg, [(x, y), (x + .23 * w, y - 9), (x + .77 * w, y - 7), (x + w, y - 2)], c, 10.5, (t - 3) / 7); trace(bg, [(x + .43 * w, y + 13), (x + .56 * w, y + 9), (x + .87 * w, y + 11), (x + .93 * w, y + 14)], c, 5.4, (t - 9) / 3)
def ink_ring(bg, x, y, rx, ry, t, c):
    a = np.linspace(-1.68, 5.04, 160); stroke(bg, x + rx * np.cos(a) + 4 * np.sin(3 * a), y + ry * np.sin(a) - rx * .045 * np.cos(a) + 5 * np.cos(2 * a), c, 9, (held(t) - 3) / 10)
def ink_arrow(bg, x, y, t, c, s=1.):
    """Loop arrow starting at x,y and landing about 130 right, 270 below (times s)."""
    t = held(t); q = lambda ps: [(x + a * s, y + b * s) for a, b in ps]
    trace(bg, q([(0, 0), (191, -76), (263, 64), (184, 63), (117, 62), (236, -33), (237, 69), (239, 107), (192, 162), (133, 196)]), c, 7.6, (t - 3) / 9); trace(bg, q([(143, 143), (139, 169), (126, 197), (127, 200), (129, 205), (171, 191), (190, 192)]), c, 8, (t - 12) / 3)

# ---------- captions ----------
_WIN_F = Path(r'C:\Windows\Fonts')
_SH_F = Path(r'D:\Video_Studio\shared-assets\fonts')
_FONT_MAP = {
    'Bold': [_WIN_F / 'segoeuib.ttf', _WIN_F / 'arialbd.ttf', _SH_F / 'Poppins-ExtraBold.ttf'],
    'Bold Italic': [_WIN_F / 'segoeuiz.ttf', _WIN_F / 'arialbi.ttf', _WIN_F / 'segoeuib.ttf'],
    'Medium': [_WIN_F / 'seguisb.ttf', _WIN_F / 'segoeui.ttf', _WIN_F / 'arial.ttf'],
}
@lru_cache(200)
def font(style, px):
    for p in _FONT_MAP.get(style, _FONT_MAP['Medium']):
        if p.exists():
            return F.truetype(str(p), max(4, round(px)))
    return F.load_default()
def textwidth(s, style, px, track=.965): return sum(font(style, px).getlength(ch) for ch in s) * 1 + (len(s) - 1) * px * (track - 1) * .55 if s else 0
def drawtext(s, style, px, c, track=.965, shear=0., soft=False):
    f = font(style, px); wd = int(textwidth(s, style, px, track) + px); k = I.new('L', (wd, int(px * 1.5))); d = D.Draw(k); x = px * .3
    for ch in s: d.text((x, px * .15), ch, font=f, fill=255); x += f.getlength(ch) + px * (track - 1) * .55
    if shear: k = k.transform(k.size, I.Transform.AFFINE, (1, shear, -shear * k.height / 2, 0, 1, 0), I.Resampling.BICUBIC)
    z = I.new('RGBA', k.size, col(c)); z.putalpha(k)
    if soft:
        g = Ops.expand(z, 14, (0, 0, 0, 0)); s0 = I.new('RGBA', g.size, (8, 8, 14, 0)); s0.putalpha(Ch.offset(g.getchannel('A'), 0, 4).filter(FX.GaussianBlur(5)).point(lambda v: round(v * .72))); s0.alpha_composite(g); z = s0
    return z
def layout(cap):
    """Resolve a caption into lines: text, style, px, centre x/y, colour. Shared by preview, checks and Resolve."""
    c = 'ink' if cap.get('ink', 'white') in ('black', 'ink') else 'white'
    if 'live' in cap:                                   # host and b-roll: two centred white lines, slanted bold
        px = cap.get('px', 58); y = cap.get('y', 1096); ls = cap['live'].split('\n'); ls_h = px * 1.16
        return [dict(text=s, style='Bold', px=px, x=cap.get('x', 540), y=y + (i - (len(ls) - 1) / 2) * ls_h, color='white', shear=.09, soft=True) for i, s in enumerate(ls)]
    lp, ap = cap.get('px', 88), cap.get('accent_px'); ap = ap or lp * 1.2; x, y = cap.get('x', 206), cap.get('y', 322)
    st = 'Bold Italic' if cap.get('italic') else 'Bold'; lead, acc = cap['lead'], cap['accent']; lw, aw = textwidth(lead, 'Medium', lp), textwidth(acc, st, ap); lim = cap.get('right', 940) - x - cap.get('step', 26)
    k = min(1, lim / max(lw, aw)); lp, ap, lw, aw = lp * k, ap * k, lw * k, aw * k
    if cap.get('center'): lx, ax = 540, 540
    else: lx, ax = x + lw / 2, x + cap.get('step', 26) + aw / 2
    return [dict(text=lead, style='Medium', px=lp, x=lx, y=y, color=c, shear=0, soft=cap.get('soft', False)), dict(text=acc, style=st, px=ap, x=ax, y=y + (lp + ap) * .565, color=cap.get('accent_ink') or c, shear=0, soft=cap.get('soft', False))]
def bbox(l):
    w = textwidth(l['text'], l['style'], l['px']); return l['x'] - w / 2, l['y'] - l['px'] * .40, l['x'] + w / 2, l['y'] + l['px'] * .36
def drawcaption(bg, cap):
    for l in layout(cap): put(bg, drawtext(l['text'], l['style'], l['px'], l['color'], shear=l['shear'], soft=l['soft']), l['x'], l['y'] + l['px'] * .02)
def drawink(bg, cap, n):
    """Ink belongs to its caption, so it can never drift across a line of text."""
    m = cap.get('mark')
    if not m: return
    t = n - cap['a']; ls = layout(cap); b = [bbox(l) for l in ls]; x0, y0, x1, y1 = min(q[0] for q in b), b[0][1], max(q[2] for q in b), b[-1][3]; c = col(m.get('color', 'inkred'))
    if m['kind'] == 'under': q = b[-1]; ink_under(bg, q[0], q[3] + m.get('gap', 20), q[2] - q[0], t, c)
    elif m['kind'] == 'ring': ink_ring(bg, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 46, (y1 - y0) / 2 + 40, t, c)
    elif m['kind'] == 'arrow': ink_arrow(bg, x1 + m.get('dx', 34), y0 + m.get('dy', 20), t, c, m.get('scale', .8))

# ---------- encoding ----------
def writer(path, alpha=False, audio=None, start=0., h264=False, crf=16):
    a = [ffmpeg(), '-v', 'error', '-y', '-nostdin', '-f', 'rawvideo', '-pix_fmt', 'rgba' if alpha else 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if audio: a += ['-ss', str(start), '-i', str(audio), '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-shortest']
    fmt = 'yuva444p10le' if alpha else 'yuv420p' if h264 else 'yuv422p10le'; a += ['-vf', f'scale=out_color_matrix=bt709:out_range=tv,format={fmt}', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    a += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-movflags', '+faststart'] if h264 else ['-c:v', 'prores_ks', '-profile:v', '4' if alpha else '3', '-vendor', 'apl0'] + (['-alpha_bits', '16'] if alpha else [])
    # stdin carries raw frames, so -nostdin must not be passed
    a.remove('-nostdin'); return subprocess.Popen(a + [str(path)], stdin=subprocess.PIPE)
