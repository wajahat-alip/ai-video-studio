"""Scene library. Every scene is a class: __init__(spec, L) loads media once, __call__(n) returns the RGB frame at local frame n.
n may run past L: the next scene's transition keeps the old one moving underneath."""
from kit import *
from kit import _noise

def beat(items, n):
    """Latest item whose 'at' has passed. Head poses change on spoken beats, 3-4 per scene, not every frame."""
    return max((i for i in range(len(items)) if items[i].get('at', 0) <= n), default=0)
def loadheads(s):
    """Poses share one scale and one anchor: the eyes. Fitting each cut-out by its own width made the face jump 11 % when the hair or the turn changed."""
    q = [(asset(h['img']), json.loads(I.open(h['img']).info.get('eyes', 'null'))) for h in s['heads']]; k0, e0 = q[0]; r = []
    if any(e is None for _, e in q): print('note: a head has no eye data, recut it with cutouts.py or its size may jump')
    pad = round(.3 * k0.width); size = (k0.width + 2 * pad, k0.height + 2 * pad)
    for h, (k, e) in zip(s['heads'], q):
        c = I.new('RGBA', size)
        if e and e0: z = e0[2] / e[2]; k = k.resize((round(k.width * z), round(k.height * z)), I.Resampling.LANCZOS); at = (round(pad + e0[0] - e[0] * z), round(pad + e0[1] - e[1] * z))
        else: at = (pad, pad)
        c.paste(k, at, k); im = shadow(paperedge(c, 6), 6, 10, 7, .38); r.append(dict(at=h.get('at', 0), im=im, k=im.width / k0.width))
    return r
def sway(n):
    """Idle tilt on the reel's own clock, so a head that lives through a cut does not twitch on it."""
    return -4 + 4 * sin(held(n) / FPS * 2.2)

class Footage:
    """host / b-roll. zoom: [from, to] is a slow eased push; a single number is a punched-in framing."""
    def __init__(s, p, L): s.src = source(p, dur=(L + 40) / FPS); s.z = p.get('zoom', 1.); s.L = L; s.at = p.get('zoom_at', (540, 760))
    def __call__(s, n):
        z = s.z if not isinstance(s.z, list) else s.z[0] + (s.z[1] - s.z[0]) * glide(n, 0, s.L); return zoom(s.src(n), z, *s.at)

def chair(bg):
    """Wooden director's chair; seat at y 1262, feet at y 1615."""
    d = D.Draw(bg)
    for a in (-1, 1):
        x, r = 540 + a * 190, 540 - a * 185
        for c, w, e in [('#180e0d', 28, 0), ('#542914', 22, 0), ('#331607', 16, -2), ('#935e38', 3, 9)]: d.line((x + e, 1280, r + e, 1611), fill=c, width=w); d.line((x + e, 1280, x + e, 1010), fill=c, width=w)
        d.rounded_rectangle((x - 24, 1112, x + 24, 1140), 9, '#2d180e', outline='#996137', width=3); d.ellipse((r - 16, 1600, r + 16, 1619), '#241410')
    d.rounded_rectangle((336, 1255, 744, 1303), 10, '#351d14', outline='#825436', width=4); d.rounded_rectangle((338, 1244, 742, 1283), 8, '#171518')

class RedCarpet:
    """Opening. Host's big colour head on her black-and-white seated body, two press photographers, meadow sky, one slow push.
    She is large from the first frame: `push` is the camera zoom from start to end and stays under about 8 %. `head_w` is her width on screen at the end."""
    def __init__(s, p, L):
        s.L = L; s.heads = loadheads(p); s.body = mono(asset(p['body']), keepred=True); s.bw = p.get('body_w', 560); s.by = p.get('body_y', 1250); s.hy = p.get('head_y', 842); s.z = p.get('push', [1.2, 1.27]); s.hw = p.get('head_w', 440) / s.z[1]; s.a = p.get('_a', 0); s.bx = p.get('body_x', 540); s.chair = p.get('chair', True)
        ph = asset('Photographers.png'); w = ph.width; s.press = []
        for b in [(0, 0, w // 2, ph.height), (w // 2, 0, w, ph.height)]: k = ph.crop(b); s.press.append(k.crop(k.getchannel('A').point(lambda x: 255 if x > 34 else 0).getbbox()))
        s.sky = asset('Meadow.jpg').convert('RGB').resize((1350, 2400), I.Resampling.LANCZOS); s.flash = p.get('flashes', [[0, 7], [1, 20], [0, 38]])
        y, x = np.ogrid[-1:1:420j, -1:1:420j]; a = np.exp(-(x * x + y * y) * 16) + .5 * np.exp(-abs(y) * 60 - x * x * 7); s.gleam = I.new('RGBA', (420, 420), '#fff6e0'); s.gleam.putalpha(I.fromarray(np.uint8(np.clip(a, 0, 1) * 255)))
    def __call__(s, n):
        t = held(n) / FPS; g = n / max(1, s.L); x = round(126 + 107 * sin(.4 * n / FPS)); bg = s.sky.crop((x, 345, x + W, 345 + H))
        poly(bg, [(448, 1250), (621, 1250), (1250, 1920), (-162, 1920)], '#a10a24'); poly(bg, [(492, 1250), (571, 1250), (976, 1920), (124, 1920)], '#ca1435')
        e = I.new('RGBA', SIZE); D.Draw(e).ellipse((300, 1610, 790, 1670), fill=(20, 10, 10, 150)); bg.paste(e, (0, 0), e.filter(FX.GaussianBlur(20)))
        if s.chair: chair(bg)
        put(bg, s.body, s.bx, s.by, s.bw); h = s.heads[beat(s.heads, n)]; put(bg, h['im'], 552, s.hy, s.hw * h['k'], sway(n + s.a))
        for j, (px, py, pw) in enumerate([(100, 1330, 480), (985, 1420, 520)]):
            d = 1 if j == 0 else -1; xx = px + d * (30 * sin(2.5 * t) - 45 * g); yy = py + 9 * cos(3 * t + j); put(bg, s.press[j], xx, yy, pw, -d * 4 * sin(t * 2 + j))
            for side, at in s.flash:
                if side == j: put(bg, s.gleam, xx + d * .4 * pw, yy - .41 * pw * s.press[j].height / s.press[j].width, 560, 0, math.exp(-((n - at) / 1.8) ** 2))
        return grain(zoom(bg, s.z[0] + (s.z[1] - s.z[0]) * g, 540, 853), n)

class Question:
    """Blue sunburst, floating head, question marks popping one by one, one red prop (phone) bouncing in.
    The head starts exactly where red_carpet left it (same size, same place): with "keep" on the star, only the world behind her changes."""
    def __init__(s, p, L): s.L = L; s.a = p.get('_a', 0); s.w = p.get('head_w', 440); s.y = p.get('head_y', [839, 890]); s.heads = loadheads(p); s.prop = shadow(prop(p.get('prop', 'phone'))); s.at = p.get('prop_at', 32); s.qa = p.get('marks_at', 18); s.sym = {c: (lambda k: k.crop(k.getbbox()))(drawtext(p.get('symbol', '?'), 'Bold', 420, c)) for c in (LEMON, BONE)}
    def front(s, n): k = I.new('RGBA', SIZE); h = s.heads[beat(s.heads, n)]; put(k, h['im'], 555 - 15 * glide(n, 8, 34), s.y[0] + (s.y[1] - s.y[0]) * glide(n, 8, 34), s.w * h['k'], sway(n + s.a)); return k
    def __call__(s, n):
        t = held(n) / FPS; bg = plain(BLUE)
        for j in range(13): a = .11 * n / FPS + j * 2 * pi / 13; poly(bg, [(518, 875), (518 + 2600 * cos(a), 875 + 2600 * sin(a)), (518 + 2600 * cos(a + .173), 875 + 2600 * sin(a + .173))], BLUE2)
        k = s.front(n); bg.paste(k, (0, 0), k)
        for i, (x, y, r, z) in enumerate([(196, 741, 22, 270), (862, 1010, -14, 250), (880, 664, -20, 180), (232, 1083, 22, 160)]):
            v = out(held(n), s.qa + 4 * i, s.qa + 12 + 4 * i, 3.85)
            if v > 0: put(bg, s.sym[LEMON if i < 2 else BONE], x + 14 * cos(t * 3 + i), y + 17 * sin(t * 2 + i), z * .62 * v, r + 6 * sin(t * 2 + i))
        v = out(n, s.at, s.at + 17, 3.85); put(bg, s.prop, 510, 1840 - 440 * v, 540 * v, 6 * sin(t * 8) * (1 - glide(n, s.at + 15, s.at + 26))); return grain(bg, n)

class PhotoCards:
    """Three live photo prints of the creator's own work thrown in on the beat over a red burst; the last grows into the exit."""
    def __init__(s, p, L):
        s.L = L; s.at = p.get('at', [-3, L * .15, L * .36]); s.sz = [(598, 704), (532, 675), (614, 717)]; s.clips = [source(c, *z, dur=L / FPS + 1) for c, z in zip(p['clips'], s.sz)]; s.top = p.get('top', 560)
    def __call__(s, n):
        L = s.L; t = held(n); bg = plain('#a50729'); d = D.Draw(bg)
        for i in range(13): r = 395 + i * 19 + 6 * sin(n * .08); d.ellipse((538 - r, 1202 - r, 538 + r, 1202 + r), outline='#bb1a34', width=2)
        burst(bg, 495, 1175, 729 * out(t, -4, 14), RED2, 16, .07 + .002 * t, .75); m, e2 = glide(t, L * .14, L * .45), glide(t, L * .37, L * .68)
        for j, c in enumerate(s.clips):
            lag = t - s.at[j]
            if lag <= 0: continue
            e = out(lag, 0, 15)
            x, y, a = [(387 - 562 * (1 - e) - 75 * m - 60 * e2, 1130 + 480 * (1 - e) - 20 * m, 9 + 4 * m + 10 * (1 - e)), (709 + 653 * (1 - e) + 70 * e2, 1200 + 225 * (1 - e) - 60 * e2, -8 - 19 * (1 - e) - 4 * e2), (530 - 133 * (1 - e) + 25 * e2, 1410 + 943 * (1 - e) - 40 * e2, 3 + 17 * (1 - e) - 5 * e2)][j]
            k = card(c(n - max(0, s.at[j])), seed=j + 3); w = k.width * (.86 + .14 * e) * .94; y = max(y, s.top + w * k.height / k.width * .53) if e > .99 else y  # never climb into the caption
            w *= .86; x = 540 + (x - 540) * .82 - 14; y = min(y - 70, 1590 - w * k.height / k.width / 2) if e > .99 else y - 70 * e   # whole print above the Instagram caption
            put(bg, k, x, y, w, a)
        for a, x, y in [(1, 815, 850), (9, 851, 760), (20, 213, 1539), (29, 149, 1469), (40, 900, 740)]:
            if 0 < t - a < 19: sparkle(bg, x, y, 60 * sin((t - a) / 19 * pi), -.21)
        return grain(bg, n)

class Drive:
    """Host rides a red convertible under the same sky; a starburst window beside her flips through her work. Everything at 24 fps, no bobbing."""
    def __init__(s, p, L):
        s.L = L; s.bust = sorted(Path(p['bust']).glob('*.png')); assert s.bust, 'bust folder is empty'; s.sky = asset('Meadow.jpg').convert('RGB').resize((1350, 2400), I.Resampling.LANCZOS); s.car = prop(p.get('vehicle', 'car')); s.wheels = p.get('wheels', [(164, 225), (703, 225)])
        s.clips = [source(c, 488, 591, dur=L / FPS + 1) for c in p['clips']]; s.flip = p.get('flip', [int(L * f) for f in (.40, .61, .80)][:len(s.clips)]); s.bw = p.get('bust_w', 600); s.exit = p.get('exit', L - 22)
        r = np.clip(66 + 13 * _noise(1, 158)[:640, :W] + 5 * _noise(42, 9)[:640, :W], 0, 255).astype('uint8'); r = Ops.colorize(I.fromarray(r), '#0e141b', '#c2c0ae'); d = D.Draw(r)
        for y, w, c in [(255, 8, '#cfaa79'), (270, 8, '#cfaa79'), (43, 7, '#e3d5b1'), (590, 17, '#e3d5b1')]: d.line((0, y, W, y), fill=c, width=w)
        k = I.new('RGB', (W * 4, 640)); [k.paste(r, (W * i, 0)) for i in range(4)]; s.road = k.convert('RGBA').resize((W * 5, 800), I.Resampling.BICUBIC).rotate(6, I.Resampling.BICUBIC, expand=True)
    def x(s, n): return 583 + 1088 * (1 - cl((n + 1) / 25)) ** 2.7 - 54 * glide(n, 14, max(20, s.exit)) - 1190 * cl((n - s.exit) / 20) ** 2.4
    def __call__(s, n):
        x = s.x(n); y = 1365 - (x - 540) * math.tan(pi / 30); sx = round(126 + 107 * sin(.56 * n / FPS)); bg = s.sky.crop((sx, 310, sx + W, 310 + H)); dl = (-1100 + (n * 12) % (W * 1.25)); put(bg, s.road, 1080 + dl, 1620 - (540 + dl) * math.tan(pi / 30))
        # window: camera on lemon first, then her work inside a starburst
        g = glide(n, s.exit, s.exit + 16); wx, wy = 325 - 646 * g, 860 - 46 * g; turn = out(n, s.flip[0], s.flip[0] + 15); e = out(n, 14, 30)
        if e > 0 and turn < 1: v = e * (1 - glide(n, s.flip[0], s.flip[0] + 9)); burst(bg, wx, wy, 205 * v, LEMON, 12, .33, .72); put(bg, camera(4), wx, wy, 365 * v, -12)
        if turn > 0:
            k = s.clips[0](n - s.flip[0])
            for c, f in zip(s.clips[1:], s.flip[1:]):
                m = glide(n, f, f + 6); c1 = round(591 * (1 - m))
                if m > 0: k.paste(c(n - f).crop((0, c1, 488, 591)), (0, c1))
            m = I.new('L', (976, 1182)); D.Draw(m).polygon([(976 * (.5 + (.33 if j % 2 else .5) * cos(j * pi / 12)), 1182 * (.5 + (.33 if j % 2 else .5) * sin(j * pi / 12))) for j in range(24)], 255); k = k.convert('RGBA'); k.putalpha(m.resize((488, 591), I.Resampling.LANCZOS)); put(bg, shadow(k), wx, wy, 440 * turn, -9 + 5 * sin(2 * n / FPS))
        rig = I.new('RGBA', (1130, 1040)); e0 = I.new('L', rig.size); D.Draw(e0).ellipse((92, 859, 1036, 939), fill=152); sh = I.new('RGBA', rig.size, '#120c19'); sh.putalpha(e0.filter(FX.GaussianBlur(20)).rotate(6, center=(565, 726))); rig.alpha_composite(sh)
        b = shadow(paperedge(asset(str(s.bust[min(len(s.bust) - 1, max(0, n))])), 5), 5, 7, 5, .37); put(rig, b, 648, 700 - s.bw * b.height / b.width / 2 , s.bw, 5.5)
        car = s.car.copy(); an = math.degrees((n * 12 + 1080 - x) / 92)
        if s.wheels:
            for cx, cy in s.wheels:
                q = car.crop((cx - 80, cy - 80, cx + 80, cy + 80)); m = I.new('L', q.size); D.Draw(m).ellipse((10, 10, 150, 150), fill=255); car.paste(q.rotate(an, I.Resampling.BICUBIC), (cx - 80, cy - 80), m.filter(FX.GaussianBlur(2)))
        put(rig, car, 565, 726, 1003, 6); v = s.x(n + .5) - s.x(n - .5)
        if abs(v) > 8:  # real motion blur on the fast entry and exit
            pre = rig.convert('RGBa'); c = min(21, 1 + 2 * int(abs(v) * .1)); acc = None
            for j, dx in enumerate(np.linspace(-.17, .17, c) * v): q = Ch.offset(pre, round(dx), round(-dx * .105)); acc = q if acc is None else I.blend(acc, q, 1 / (j + 1))
            rig = acc.convert('RGBA')
        put(bg, rig, x - 565 + 565, y - 726 + 520); return grain(bg, n)

class Spin:
    """One object makes a full turn while loud printed grounds change under it about six times a second: 'completely different'."""
    PAL = ['#e04629', '#fb93b9', '#00b4cc', '#3131c1', '#ffbe00', '#009f66', '#a02d89', '#f34285']
    def __init__(s, p, L): s.L = L; s.j0 = p.get('from', 0); s.turn = p.get('turn', 53); s.words = p.get('words', ['FILM', 'PLAY', 'ROLL']); s.order = p.get('order', [3, 1, 2, 4, 0, 5]); s.rate = p.get('hold', 4); s.g = {}; s.obj = p.get('object')
    def ground(s, j):
        k = s.order[j % len(s.order)]
        if k in s.g: return s.g[k].copy()
        rng = np.random.default_rng(42 + k); P = s.PAL; bg = plain([SAND, '#133bac', '#fff7e8', INK, SAND, '#07975b'][k])
        if k in (0, 4):
            for a in range(18):
                for b in range(6): put(bg, drawtext(s.words[(k + a) % len(s.words)], 'Bold Italic', 120, P[(b + a * 3) % 8]), b * 262 + 98 * (a % 2) - 60, a * 119 + 6, None, int(rng.integers(-6, 7)))
        elif k in (1, 5):
            for a in range(18): q = a * 2.4; burst(bg, 540 + rng.integers(386, 577) * cos(q), 945 + rng.integers(730, 984) * sin(q), float(rng.integers(90, 211)), '#ff7297' if k == 1 else '#ffdf28', int(rng.integers(4, 8)), q, .41)
        elif k == 2:
            for r in range(25, 0, -1): burst(bg, 540, 951, 76 + 53 * r, P[(r + 1) % 8], 15, .23, .72, 1.36)
        else:
            for a in range(61): q = I.new('RGBA', (550, 384), P[a % 8]); q.putalpha(tornmask(550, 384, 15, a)); put(bg, q, int(rng.integers(-100, 1200)), int(rng.integers(-60, 1980)), None, int(rng.integers(0, 180)))
        s.g[k] = bg; return bg.copy()
    def __call__(s, n):
        u = .64 * cl(n / s.L) + .36 * glide(n, 0, s.L); bg = s.ground(max(0, n) // s.rate); k = shadow(paperedge(asset(s.obj), 14)) if s.obj else camera(round(s.j0 + s.turn * u)); put(bg, k, 540, 935 + 68 * sin(u * 2 * pi), 1130, -8 + 17 * sin(u * pi))
        d = I.new('L', (1, H)); d.putdata([round(215 * glide(y, 1120, 1480)) for y in range(H)]); bg.paste(plain('#0c0a1c'), (0, 0), d.resize(SIZE)); return grain(bg, n)   # dark foot so the caption reads

class Paper:
    """The approved childhood look: bone paper, black-and-white archive cut-out, red burst with lemon rim, blue pencil stars. Two cut-outs swap sideways on one burst.
    The person is full size from the first frame; the burst and stars arrive around them. grow / shrink exist for objects only."""
    def __init__(s, p, L): s.L = L; s.sub = [asset(x) for x in p['subjects']]; s.at = p.get('swap', [L // 2])[:len(s.sub) - 1]; s.x = p.get('x', 540); s.x = s.x if isinstance(s.x, list) else [s.x] * len(s.sub); s.y = p.get('y', 1186); s.w = p.get('w', 981); s.w = s.w if isinstance(s.w, list) else [s.w] * len(s.sub); s.grow = p.get('grow', False); s.shrink = p.get('shrink', False)
    def __call__(s, n):
        bg = plain(SAND); t = held(n); L = s.L; away = glide(n, L - 14, L - 1) if s.shrink else 0; j = sum(n >= a for a in s.at); a0 = 0 if j == 0 else s.at[j - 1]; k = held(n - a0); appr = 1 - out(n, -4, 14, 3.2) if s.grow else 0
        r = glide(n, 1, 16) * (1 - glide(n, L - 14, L - 3) if s.shrink else 1); turn = max([glide(n, a - 8, a + 7) * (1 - glide(n, a - 8, a + 7)) * 4 for a in s.at], default=0); rimburst(bg, 532, 1076 + 48 * (1 - r), r * (548 + 26 * turn), .24 + .1 * j + .001 * n)
        for i, (x, y, q, a) in enumerate([[(174, 748, 60, .74), (811, 570, 74, -.22), (895, 915, 48, .97)], [(287, 584, 52, .21), (770, 588, 62, .96), (800, 1330, 60, .26)]][j % 2]): pencilstar(bg, x, y, q * r, a, cl((k - 7 - 4 * i) / 7))
        trace(bg, [(248, 575), (204, 575), (109, 623), (91, 697)] if j % 2 == 0 else [(831, 1443), (891, 1421), (929, 1383), (934, 1332)], BLUE, 9, cl((k - 7) / 6) * (1 - away))
        for i, q in enumerate(s.sub):
            inn = 1. if i == 0 else glide(n, s.at[i - 1] - 8, s.at[i - 1] + 7); gone = glide(n, s.at[i] - 8, s.at[i] + 7) if i < len(s.at) else 0
            if inn <= 0 or gone >= 1: continue
            ap = appr if i == 0 else 0; put(bg, q, s.x[i] + 60 * ap + 1092 * gone - 1080 * (1 - inn) + 10 * glide(n, 0, L), s.y + 640 * ap + 58 * gone + 80 * (1 - inn) + 330 * away, s.w[i] * (1 - .38 * ap - .5 * away + .03 * glide(n, 0, L)), -9 * ap - 3 * gone + 4 * (1 - inn))
        return grain(bg, n)

class Bloom:
    """Black-and-white paper cut-out grows its burst, then colour floods out from it until it IS the live clip. No cut in the middle."""
    def __init__(s, p, L): s.L = L; s.src = source(p['clip'], dur=(L + 40) / FPS); s.m = asset(p['mask']).getchannel('A').resize(SIZE); s.at = p.get('flood', int(L * .36)); s.c = p.get('centre', (432, 742))
    def __call__(s, n):
        a = s.at; live = s.src(max(0, n - a))
        if n >= a + 26: return grain(live, n)
        q1 = glide(n, a - 6, a + 16); z = .865 + .135 * q1; cx, cy = 540, 960 + 150 * (1 - q1); bg = plain(SAND); t = held(n); r = glide(t, 5, 24); X = lambda x: cx + (x - 540) * z; Y = lambda y: cy + (y - 960) * z
        by = Y(s.c[1]) + 60; rimburst(bg, X(s.c[0]), by, min(600, by - 540) * r, .24)   # rays stop below the caption
        for j in range(3): pencilstar(bg, 160 + 365 * j, 640 + 90 * cos(j * 3), (58 + 12 * j) * r, t * .01, 1)
        k = mono(live); k.putalpha(s.m); put(bg, k, cx, cy, W * z); g = glide(n, a, a + 23)
        if g > 0:
            col_ = I.blend(mono(live), live, glide(n, a, a + 20)); full = I.new('RGB', SIZE); pad = Ops.expand(col_, 1); full = zoom(col_, 1).transform(SIZE, I.Transform.AFFINE, (1 / z, 0, 540 - cx / z, 0, 1 / z, 960 - cy / z), I.Resampling.BICUBIC); y, x = np.ogrid[:H, :W]; d = np.hypot(x - X(s.c[0]), y - Y(s.c[1])); w = np.clip((g * 2600 - 300 - d) / 338 + .5, 0, 1)
            inside = polymask([(X(0), Y(0)), (X(W), Y(0)), (X(W), Y(H)), (X(0), Y(H))]).filter(FX.GaussianBlur(1)); m = I.fromarray(np.uint8(w * 255)); bg.paste(full, mask=Ch.multiply(m, inside))
        return grain(bg, n)

class Comments:
    """Match cut of real comments on black: same avatar and name position on every card, one card every 8-10 frames, first one held longer."""
    def __init__(s, p, L): s.k = [asset(x) for x in sorted(map(str, Path(p['folder']).glob('*.png')))][:p.get('count', 99)]; assert s.k, 'no comment cards'; s.hold = p.get('hold', 9); s.first = p.get('first', 16); s.w = p.get('w', 800); s.y = p.get('y', 960)
    def __call__(s, n): j = 0 if n < s.first else 1 + (n - s.first) // s.hold; bg = plain('#000000'); put(bg, s.k[j % len(s.k)], 540, s.y, s.w); return bg

class Typewriter:
    """'First idea': red typewriter slides in and types a photo out of itself."""
    def __init__(s, p, L): s.L = L; s.src = source(p['clip'], 657, 585, dur=L / FPS + 1); s.tw = prop('typewriter'); s.exit = p.get('exit', L - 8); s.top = p.get('top', 560)
    def __call__(s, n):
        bg = plain(SAND); a = out(n, -5, 13, 3.85); g = glide(n, s.exit, s.exit + 18); x = 500 + 1173 * (1 - a) - 1342 * g; r = I.new('RGBA', (733, 840), BONE); r.paste(s.src(n), (38, 125)); D.Draw(r).line([(44, 79), (689, 79)], fill='#b1afa4', width=2); r.putalpha(tornmask(733, 840, 7, 298)); r = shadow(r)
        up = out(held(n), 10, 33); r = r.resize((round(r.width * .86), round(r.height * .86)), I.Resampling.LANCZOS); put(bg, r, x, max(s.top + r.height * .46, 1230 - 300 * up), None, -2); e = I.new('L', SIZE); D.Draw(e).ellipse((x - 390, 1530, x + 390, 1615), fill=105); bg.paste(plain(INK), (0, 0), e.filter(FX.GaussianBlur(26))); put(bg, s.tw, x, 1355 + 89 * (1 - a), 760, 2 - 2 * sin(2 * held(n) / FPS)); return grain(bg, n)

class Projector:
    """'Final cut': two film strips, projector, its beam opens a window onto the next shot; the window grows to full frame while the shot keeps its scale. `focus`: the point of the shot shown first."""
    def __init__(s, p, L):
        s.L = L; f = [I.open(x).convert('RGB') for x in p['stills']]; h = max(5, len(f)); f = (f * 3); s.a, s.b = filmstrip(f[:5]), filmstrip(f[5:10] if len(p['stills']) >= 10 else f[len(p['stills']) // 2:][:5]); s.nxt = source(p['next'], dur=(L + 40) / FPS); s.pj = Ops.mirror(prop('projector')); s.fly = p.get('fly', L - 18); s.foc = p.get('focus', (540, 850))
    def __call__(s, n):
        bg = plain(BLUE); fl = glide(n, s.fly, s.fly + 18); lag = n / FPS; up, lo = glide(n, -12, 9), glide(n, -9, 13); put(bg, s.a, 681 - 128 * lag + 1140 * (1 - up), 190 - 500 * (1 - up) - 567 * fl, 1671, 5 + 11 * (1 - up)); put(bg, s.b, 381 + 128 * lag - 1140 * (1 - lo), 1700 + 549 * (1 - lo) + 593 * fl, 1612, -6 - 13 * (1 - lo))
        x = 338 + 1391 * (1 - out(n, -3, 16, 3.85)) - 159 * fl; put(bg, s.pj, x, 1080, 430); li = out(n, 14, 26); a = out(n, 17, 28, 3.85)
        if li > 0 and fl < .9: b = I.new('RGBA', SIZE); D.Draw(b).polygon([(x + 205, 1126), (x + 205 + 420 * li, 745), (x + 205 + 420 * li, 1225), (x + 205, 1164)], (255, 249, 184, 139)); bg.paste(b, (0, 0), b)
        if a > 0:   # the window opens, the picture inside keeps its scale: a person must not grow from thumbnail to full frame
            w, hh = 372 * a + 750 * fl, 420 * a + 1560 * fl; cx, cy = 752 - 212 * fl, 1000 - 40 * fl; an = math.radians(-3 * (1 - fl)); ca, sa = cos(an), sin(an); P = lambda e: [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in [(-w / 2 - e, -hh / 2 - e), (w / 2 + e, -hh / 2 - e), (w / 2 + e, hh / 2 + e), (-w / 2 - e, hh / 2 + e)]]
            full = I.new('RGB', SIZE); full.paste(s.nxt(n - 17), (round((752 - s.foc[0]) * (1 - fl)), round((1000 - s.foc[1]) * (1 - fl)))); poly(bg, P(12), BONE); bg.paste(full, mask=polymask(P(0)))
        return bg if fl > .98 else grain(bg, n)

SCENES = dict(host=Footage, clip=Footage, red_carpet=RedCarpet, question=Question, photo_cards=PhotoCards, drive=Drive, spin=Spin, paper=Paper, bloom=Bloom, comments=Comments, typewriter=Typewriter, projector=Projector)

# ---------- transitions: fn(old, new, u 0..1, frame, opts) ----------
def torn(y, amp=1): return [(x, y + amp * (45 * sin(x * .005) + 12 * sin(x * .093) + 7 * cos(x * .39))) for x in range(0, W + 6, 3)]
def star_in(a, b, u, n, o):
    """A flat star swallows the old shot and a second star inside it already opens the new one: no empty frames, no fade."""
    c = o.get('color', 'blue'); k = a.copy(); x, y = o.get('at', (525, 873)); burst(k, x, y, 2300 * glide(u, 0, .72), c, 13, .17, .72); r = 2300 * glide(u, .26, 1)
    if r > 3: k.paste(b, mask=polymask(rays(x, y, r, 13, .17, .72)))
    return b if u >= 1 else k
def iris(a, b, u, n, o):
    """Round opening from a lens in the old shot: we look through it at the next one."""
    x, y = o.get('at', (540, 760)); r = 1500 * glide(u, 0, 1); k = a.copy(); pts = lambda q: [(x + q * cos(i * pi / 90), y + q * sin(i * pi / 90)) for i in range(180)]
    if r > 2: poly(k, pts(r + 34), INK); poly(k, pts(r + 12), BONE); k.paste(b, mask=polymask(pts(r)))
    return b if u >= 1 else k
def pan(a, b, u, n, o):
    """One long sheet of paper: the camera slides to what the person is looking at. side 1 = it is on the right."""
    s = round(W * glide(u, 0, 1)); d = o.get('side', 1); k = a.copy(); k.paste(a, (-d * s, 0)); k.paste(b, (d * (W - s), 0)); return k
def torn_up(a, b, u, n, o): k = a.copy(); e = torn(2010 - 2150 * glide(u, 0, 1)); k.paste(b, mask=polymask(e + [(W, H + 60), (0, H + 60)])); poly(k, e + [(x, y - 16) for x, y in e[::-1]], BONE); return k
def diagonal(a, b, u, n, o): k = a.copy(); y = 2150 - 2300 * glide(u, 0, 1); k.paste(b, mask=polymask([(0, y), (W, y - o.get('slope', 224)), (W, 2220), (0, 2220)])); return k
def roll(a, b, u, n, o): s = round(H * glide(u, 0, 1)); k = b.copy(); k.paste(a.crop((0, s, W, H)), (0, 0)); D.Draw(k).line((0, H - s, W, H - s), fill=BONE, width=12); return k
def portal(a, b, u, n, o):
    """A lemon-rimmed star opens from the person's back. The old figure is under the star and leaves with it."""
    x0, y0 = o.get('at', (325, 860)); v = glide(u, 0, 1); x, y = x0 + (540 - x0) * v, y0 + (960 - y0) * v; r = 1750 * v; k = a.copy(); rim = 14 + 67 * glide(u, 0, .2) * (1 - glide(u, .45, .9))
    if r + rim > 3 and v < 1: burst(k, x, y, r + rim, LEMON, 14, .09 * v, .73, 1.25)
    k.paste(b, mask=polymask(rays(x, y, max(1, r), 14, .09 * v, .73, 1.25))); return b if v >= .999 else k
TRANS = dict(star=(star_in, 10), torn=(torn_up, 12), diagonal=(diagonal, 16), roll=(roll, 10), portal=(portal, 14), iris=(iris, 14), pan=(pan, 14))
