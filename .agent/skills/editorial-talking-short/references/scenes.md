# Scenes: what a thought can look like, and the code for it

Contents: how a plan is written · the hook · only a recording · numbered rules · speaking to the camera · one thing is named · numbers, time, order · many things, connections · nothing, disappearance · sorting out a mess · titles and captions · places on the screen · all calls and their parameters · free building · the end

## How a plan is written

`plan.py` is ordinary Python. Every number is a frame of the finished short. `T('word')` is the frame on which a word is said; `T('the', 3)` its third time in the whole short; `T('and', after=345)` the first one after a frame; `T(17)` word number 17. For small words take `after=` or the number, counting goes wrong as soon as something is cut. `plan` prints every scene with its first and last words: read that list. Words are matched without case and punctuation, as they are after your corrections.

```python
from kit.scenes import *
P = Plan(); T = P.T

# "Here are the only three workflows you need"
s = P.scene('only three workflows', 0, T("I've"))
a = s.shot(face=(420, 880), width=330, push=1.06)      # head left, so that captions have room at the right
s.title(['only', 'three'], ['workflows'], behind=a)
s.captions(a)

P.done()
```

A whole plan with six scenes: [example_plan.py](example_plan.py).

Scenes follow each other without a gap, the first begins at 0, the last ends at `P.dur`. Inside a scene the order of the calls is the order of the layers: later = in front. `s.captions()` comes last: it writes every word that is said in the scene and stands in no title.

**Before writing code**, write beside every sentence: what must be understood → which movement shows it. If the answer is "nothing, she just says it", stay on the speaker with another framing; that is a good scene too.

## The hook (first 2-4 seconds)

The picture must stop a thumb without sound. In this order of strength:
1. An unusual vantage or a big thing right at the lens (a generated shot, or a real pickup): seen from inside the thing that is spoken about, from above, a hand coming at us.
2. The strongest real picture of the piece, moving, with the title on the first strong word.
3. The speaker close, from the first frame in the middle of a movement, title behind the head.

With nothing but the speaker, take 3: begin about 1.45 times closer and go back in 30 frames, `push=[(0, 1.45), (32, 1.0)]`, while the title comes up behind the head. Look at frame 0: open eyes, a hand on its way, a look into the lens. When the eyes are closed there, begin with another picture of the same moment for 10 to 15 frames, a detail or a wide size, and cut to the face on the strong word.

The first title stands on the screen within a second. No greeting, no logo, no empty first frame. If the first sentence is slow, begin with a later, stronger sentence only when it is complete by itself.

## Only a recording, no photos

Most people send nothing else. It is enough; this is what a recording offers, in the order of worth:
- **The hands and the face.** Three fingers at "three", a hand that pushes something away: frame it so that it is seen, and put the cut there.
- **Details of the place**, cut out at their real pixels: `short.py crop <project> HAND <master frame> <x> <y> <width>` (middle and width in 0..1), then `s.card('HAND')`, `s.around([...])` or `s.photo('HAND')`. A 4K recording gives sharp cards of the microphone, the desk, the lamp, a hand. They must fit the word like any picture.
- **The whole recording as a thing**: a horizontal original as a card when the speech names a video, `s.card('SRC', shape='wide')`.
- **Type and numbers that do something**: roll, counter, ticks, steps.
- **The same shot in another state**, when the speech is about exactly that (a sketch, black and white, a cartoon). Make the clip with ffmpeg, `add` it with `--twos` when it is drawn on twos on purpose. Look hard at the face; if it is ugly, leave it out.

Do not use all of them. With one camera the danger is sameness: change size, side and height of the head from scene to scene, and keep one close, quiet scene without any graphics.

## Numbered rules: first, second, third

The most common shape of such a speech. When the rules follow each other within six seconds, take `steps`. When each has its own sentences, give each a chapter scene of one to two seconds, always built the same, so that the viewer counts along; that is the one repetition that is wanted:

```python
s = P.scene('rule 1', T('First'), T('while'))
a = s.shot(face=(400, 870), width=440)
s.title([('1', 'First')], ['model', ('for the job', 'for')], says='the job', behind=a, size=330, low_size=170)
s.captions(a)
```

## The speaker: `shot`

`s.shot(key='SRC', face=(x, y), width=w, push=1.05)` – face = where the head stands on the screen, width = how wide the face is there.
- wide: width 200-240 · normal: 260-330 · close: 400-480, as far as the recording allows: `start` says the smallest and the largest face. When the smallest is 430 already, think in steps from there: 430 · 520 · 640 · 900 for one macro. Next shot of the same recording: change by at least a fifth **and** move the head, or it looks like a mistake.
- The head is not in the middle all the time: x 400-440 or 640-680 leaves room for captions and cards.
- `push` 1.04-1.08 over the shot, or `push=[(f0, 1), (f1, 1.25)]` for one clear move of 25-60 frames. Not both, not in and out.
- `t0`, `t1` inside a scene: two shots in one scene, cut on a word.
- A shot may not run through a removed pause; `check` names the frame. Cut there.

## One thing is named: a person, a book, a product, a place

- `s.photo('KEY', see=((.5, .4, 1.0), (.5, .36, 1.12)))` – the real picture fills the screen, the camera goes slowly to what matters (x, y in 0..1, zoom). `dark=30` if words stand on it.
- `s.card('KEY', at=(250, 620), wide=330, come='shrink')` – first the whole screen, then in 25 frames the card beside the speaker: "this is he, and she tells about him". `come='rise'` when it only needs to be seen. `shape`: tall, square, wide, photo. The speaker stands at the other side.
- `P.scene` on a clip: `s.shot('CLIP', frm=0)` – a real or generated action that is exactly the word said.

The picture is there from the first frame of its scene; an empty scene that waits for its picture looks broken.

## Numbers, time, order

- A year, a price, a count: `s.roll(2026, 1940, T('a'), T('1940'), behind=a)` – winds from what the viewer knows to what is meant. `s.roll('1,000', '1,000,000', …)`.
- A long wait, a growing price, versions: `s.counter(['9 am', '10 am', …, '5 pm'], t0=T('all'), t1=T('waiting'))` – the last label lands on the plate.
- Every time, every day, all of them done: `s.ticks(['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], [frames])`.
- Steps, parts, a method, several items: `s.steps([('Gather', T('gather'), 'KEY or None'), …], enter=frame, leave=frame)` – the speaker shrinks into a window, the items open one by one on their words, the window opens again. Up to 6 items, words of one or two syllables if possible. Not longer than about 6 s, or change the picture in the window with `end=dict(t=frame, face=…, width=…)`.

## Many things, one source, connections

- Examples hang around the head: `s.around(['A', 'B', …], behind=a)` up to six, straight, at different heights. They do not line up into a grid.
- `s.strip([...], behind=a)` – a row runs behind the head and slows on the last ones.
- One thing leads to another: `s.tilt('TOP', 'BOTTOM', t0, t1, go=T('spotting'), rest=T('connections'))` – both pictures are one space, one camera move goes from the first down to the second; the title lands with the camera.

## Nothing, gone, forgotten

`leave=frame` in a title: the letters fly away like air. Use it once, for a word that means it.

## Mess becomes order

`s.title('Creativity', ['not', 'random'], shuffle='random')`: the letters of that word change places three times and then stand right.

## Titles

`s.title(top, low, behind=a, y=…, size=…, out=…)`. top = one white line (one word: letters rise one after another; a list: word by word). low = the narrow serif on the plate, each word on its frame. Either may be left out.
- One title per scene, 1-4 words, the ones a person would remember. Not every scene needs one.
- Shown differently from what is said: `('$1M', 'million')` = shown, said. Other words the title replaces: `says='one million dollars'`.
- Without `y` it finds its place over the hair. The head may touch the lowest letters, not hide a word: `check` tells.
- On a photo put it where the picture is quiet; low titles stand at y 1350-1500.

## Captions

`s.captions(a)` beside the head of shot a; they keep to the head when the camera moves. On pictures without a head: `s.captions(x=90, y=900)`, near the thing that is spoken about. Two shots in one scene: call it for each with `t0`, `t1`. `side='left'`. They are small on purpose (64 px); the big words are the titles.

## Places on the screen

1080 × 1920. Words stay between y 110 and 1600 and 36 px from the sides: the rest is under the buttons of the apps. The eye is at the head; what matters stands near it.

## All calls and their parameters

Frames are master frames. What stands after `=` is the default; leave it out unless you need it.

| Call | Parameters |
|---|---|
| `P.scene(name, t0, t1)` | the name becomes the name of the comp: `SH01 name` |
| `T(word, n=1, after=0)` | frame of a word; `T('word').out` is where it ends |
| `s.shot(key='SRC')` | `face=(x, y)`, `width=`, `push=`, `ease=`, `t0=`, `t1=`, `frm=` first frame of a clip, `at=(.5, .4)` and `zoom=` instead of a face, `look=1` |
| `s.photo(key)` | `see=((x, y, zoom) from, to)`, `dark=0..60`, `blur=`, `t0=`, `t1=` |
| `s.title(top, low)` | `y=`, `x=540`, `size=196`, `behind=shot or False`, `at=` first frame, `out=` last frame, `shift=` px of the plate to the side, `shuffle='word'`, `leave=frame`, `says='other words it replaces'`, `low_size=` size of the plate line by itself |
| `s.captions(shot)` | `side='left' or 'right'`, `t0=`, `t1=`, `size=64`, `x=`, `y=` when no head is there, `skip='words not to show'`, `dark=True` on paper and other light grounds |
| `s.card(key)` | `at=(x, y)` its middle, `wide=420`, `shape='tall'`, `come='rise' or 'shrink'`, `t0=`, `leave=`, `see=` |
| `s.steps(rows)` | rows `(text, frame, key or None)`; `enter=`, `leave=`, `title=`, `end=dict(t=, face=, width=)` |
| `s.roll(a, b, t0, t1)` | `y=`, `x=`, `size=290`, `behind=`, `out=` |
| `s.counter(labels)` | `frames=[…]` or `t0=`, `t1=`; `y=`, `size=250`, `behind=`, `out=` |
| `s.ticks(labels, frames)` | `y=1130`, `out=` |
| `s.strip(keys)` | `y=268`, `high=420`, `behind=`, `t0=`, `t1=` |
| `s.around(keys, behind)` | `wide=230`, `places=[(x, y), …]`, `t0=`, `t1=` |
| `s.tilt(top, bottom, t0, t1, go, rest)` | `see=((x, y, zoom), (x, y, zoom))` |
| `s.dark(percent)` | darkens what is behind the words, `t0=`, `t1=` |
| `P.music` | `P.music = dict(file='/path/song.wav', under=-20)`: 20 dB under the voice, fades at the end; only a song the person gave or has the right to |
| `s.front(shot, t0=, t1=)` | the speaker once more, cut out, in front of all added before |

## Free building

Everything above is made of layers you can add yourself when no scene fits the thought:
`P.add(s.c, 'shape', 'NAME', items=[dict(t='path', path=box(x, y, w, h), fill=P.PLATE)], p=[0, 0])`, `P.text(s.c, 'words', x, y, size, 'title'|'small'|'serif')`, `P.add(s.c, 'img'|'foot', …)`. Any of `p` (place), `s` (scale), `r`, `o`, `blur`, `path`, `trim` may be keys: `K([(frame, value), …], CURVE)`. Curves: `REST` for a big move between two rests, `CAM` for a slow camera, `LAND` arrives and settles, `LEAVE` / `ENTER` at a cut, `LIN`, `SNAP`. `rrect(w, h, r, x, y)`, `dict(t='ell', size=[w, h], at=[x, y])`. `P.sound('click'|'tick'|'thud'|'paper'|'key', frame, dB)`. `s.front(a, t0, t1)` puts the speaker in front of what was added before.

Build something new only out of real things and type: a full screen of drawn objects was turned down every time.

## The end

Close the first thought: the answer to the hook, in one picture. Best is a new vantage on the same place or the thing from the beginning, seen differently. One slow move, nothing after it. If the person asks something of the viewer ("comment 3"), that is the last title, big, with the speaker.
