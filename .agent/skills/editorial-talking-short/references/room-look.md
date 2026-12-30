# Room Look Motion Architecture (9:16 Reels/Shorts & 16:9 YouTube Hooks)

Graphics live inside the speaker's real room and lighting — never on flat empty backgrounds. Render via **HyperFrames (HTML/CSS/GSAP)** or **FFmpeg + Python**.

## Minimum Text Sizes & Margins

| Frame | Headline (min) | Secondary Text (min) | Side Margin |
|---|---|---|---|
| 3840 x 2160 | 192 px | 88 px | 190 px |
| 1920 x 1080 | 96 px | 44 px | 96 px |
| 1080 x 1920 | 96 px | 48 px | 120 px |

- **Safe Zone (1080x1920):** `x: 120-960`, `y: 250-1600`, and `x <= 845` below `y: 1135` (mask: `assets/safezone.png`).
- **One short line of text:** Up to 5 words next to the hero (captions & real screenshots excluded).
- **One accent color** on one active element at a time; when a new element gets it, the previous goes quiet.

## Pacing & Camera Curves

- **Land on the spoken word:** Finish arriving on the spoken word or 1-2 frames early (start move 8-14 frames earlier).
- **Hold key visuals ~48 frames** (~2s at 24fps; minimum 24f in fast <=15s hooks; ~16f per word to read).
- **A hold is never a still:** Camera moves visibly (`>= 3%` frame width/sec), footage plays, and an internal detail stays alive (playhead, highlight, counter, typing).
- **Parallax depth:** Foreground graphics move 6-12% of frame; background footage moves ~0.4x of that.
- **No accidental jump-cuts in face size:** Either a slow 6-8% push over the shot, or a deliberate >=1.6x framing jump on a new thought (never 1.1-1.6x). Show at least 3 framing sizes (`wide`, `medium`, `close`).

```python
def land(t):       # 0..1 arrival: sharp start, soft settle
    return 1 - (1 - t) ** 4

def travel(t):     # 0..1 smootherstep for camera / cross-frame moves
    return t * t * t * (t * (6 * t - 15) + 10)

def scene_camera(t, a=0.18, hold=0.30):  # never reaches zero speed during hold
    lo = 0.5 - hold / 2
    if t > 0.5:
        return 1 - scene_camera(1 - t, a, hold)
    slow = hold / (1 - 2 * a)
    if t >= a:
        return lo + slow * (t - a)
    u = t / a
    return lo - slow * (a - t) - (lo - slow * a) * (1 - u) ** 3
```

## 7 Valid Cut Motivations (Never Fade; Never Repeat Wipes Back-to-Back)
1. **Object becomes the next world** (clip shrinks into timeline; phone becomes red ground).
2. **In-world wipe** belonging to the new scene.
3. **Go through something** (window, lens, door, chat attachment).
4. **Person stays, world changes** behind them.
5. **Match cut** (same place, same size).
6. **Follow gaze or direction** (leave left -> enter right, unless path crosses face).
7. **Back to the honest face** (plain hard cut when a graphic idea finishes; keep 1-2s calm moments for honest lines & CTA).

## Signature Room-Look Scene Blueprints
- **Title behind person:** Darken room ~33% over 8 frames; word rises from behind shoulders at 80-90% frame width; foreground cutout cleanly occludes letters without hiding key characters.
- **Posts / Comments:** Hero post 45-60% frame width tilted 6-10 deg in perspective; supporting posts deeper/softer behind; highlight key phrase on the spoken word.
- **Shot becomes a timeline:** Pull out from live playing shot so it becomes a clip on an NLE track (with ruler, clip name, audio waveform, playhead splitting on the word).
- **Clip into chat UI:** Cursor lifts clip into a light chat box (contrast after dark timeline), types message letter-by-letter, clicks send, dives back into attachment.
- **Curved row of playing clips:** Real work playing as tall cards sliding behind cutout speaker (largest/most colorful moment).
- **Swinging object (tag/ticket/coin):** Hangs close to camera from top, overshoots once by a few degrees, settles with room lighting.

## Room-Look QA Checklist
- [ ] Eyes and mouth never covered; face seen in >= 3 sizes.
- [ ] No scene looks like a flat slide on an empty background; 3 depth layers present.
- [ ] Movement check: compare two frames 12 frames apart mid-scene — outer hero corner moves >= 1.5% of frame width.
- [ ] No text cut off, misspelled, outside safe zone, or gone before readable.
- [ ] With sound off, visuals alone tell what the video is about.
