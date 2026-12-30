# Collage look

The target is `assets/look/final_1fps.jpg`: the finished reel "Hi, I'm Kareema", one frame a second. Open it, `type_on_red.jpg` and `live_caption.jpg` before doing anything: matching them is the job. `dense_1.jpg` to `dense_3.jpg` show the transitions in small steps; take the movement from them, not the size of the person, which was fixed later. Names on the comment slips are covered in these pictures only. The rules in `SKILL.md` hold here too, except where this file says otherwise.

What makes this reel work, on top of the shared rules:
1. **Graphics and life alternate.** About 25 s of the 53 are collage; the rest is the host, real b-roll and comments.
2. **One small kit of parts.** Five colours, one typeface, one burst shape, one paper texture. Variety comes from ideas, not from styles.
3. **Handmade timing.** Camera, car and footage move at 24 fps; cut-outs, ink and props step at 15. Entrances ease out hard, nothing bounces, no element fades in.
4. **A person keeps one size.** Small at first and big a second later reads as a mistake.

## Where it differs from the room look

| | Room look | Here |
|---|---|---|
| Size of the person | At least three sizes | One framing for all host shots, eyes lined up between poses. `faces` checks it |
| Background | Never an empty flat ground behind an object | Flat paper grounds are the look: bone, blue, red |
| Colour | One accent | The colours of the kit (top of `scripts/kit.py`), no others. Only the printed grounds of `spin` are louder |
| Type | Two weights, headline 96 px and up | Medium 88 px line and a 1.2 times larger Bold or Bold Italic line; slanted Bold 58 px on live shots. A long line shrinks to fit |
| Captions | At chest height | At chest height on live shots; on graphic scenes a two-line heading above the picture |
| Movement in a hold | Camera at least 3% of the width a second | One slow push of 6 to 8% over the scene; props and ink keep stepping |
| Overshoot | Once, for a hanging object | Never |
| Shadows | None under everything | A soft paper shadow under cut-outs and prints |
| Sync | On the word or up to 2 frames before | The same; under a wipe a caption may switch up to 2 frames after its word |
| Comments | Cards standing in the room | Torn slips on black, name and avatar locked in one place |

The words stay editable: every caption is a native Text+ in Resolve, never burned into a motion layer. The collage itself is rendered.

## Workflow

These steps replace steps 2 to 8 of "How to work". Read the reference named at each step when you reach it. Steps 1, 4 and 6 wait for an answer, unless the person said to go to the end.

1. **Script.** 45-55 s, about 130-155 words, 35-40 caption phrases of 1-4 words. Arc: who I am → the question everyone asks → "I looked at my work" → the common root (three images: childhood, curiosity, imagination) → why it matters, with proof (comments) → offer → CTA "Comment “WORD” below and I'll DM you the link!". Get their OK on the text.
2. **Host.** Real camera footage and the voice recorded on set: `host_and_art.md`. Fix the colour before cutting anything out, by step 3 of "How to work": a head cut from flat, grey footage looks dead on the bright paper.
3. **Speech cut.** Export the voice as one WAV; transcribe with word timings. This file is the clock for everything else.
4. **Scene plan.** One row per phrase: frames (24 fps), scene, what it shows, caption split, and how we get there from the previous scene (`cuts.md`). Pick from `scenes.md`. Send the plan as a short table.
5. **Assets.** Cut out the host (`cutouts.py`), collect her own clips, comments, b-roll. New art follows the prompt in `host_and_art.md`. Look at each cut-out on a coloured ground.
6. **Sample first.** Render 5-8 s with two scenes and one transition, show it, wait for an answer. It is much cheaper to change a sample than a full reel.
7. **Full render and checks.** `check`, `contrast`, `faces`, `sheet`, `preview`; then `qa.md`.
8. **DaVinci.** `resolve.md`: a new timeline with separate tracks for footage, motion, ink, text. Never edit existing timelines.
9. **Music and mix.** `sound.md`.
10. **Delivery.** A 1080×1920 preview, then the 4K master from Resolve, plus the `.drt`. Say plainly what was not checked.

`do_and_dont.md` lists what works in this look and what doesn't. Read it once at the start; most of its lines cost a full revision.

## Running the engine

Everything is described by one `reel.json`. `example_reel.json` is a complete 55 s reel that uses every scene type; its footage is not included, so read it as a pattern. Paths in it are relative to the file.

```bash
K="<folder of this skill>/scripts/run.sh"
"$K" cutouts.py host.mp4 cut heads --t 0.5 1.2 3.6      # also: body, bust
"$K" words.py voice.wav words.json words2.json           # real word starts, for "words" in reel.json
"$K" comments.py comments.json slips
"$K" render.py reel.json check                          # captions against speech, cuts, stray frames, safe zone
"$K" render.py reel.json contrast                       # does every caption read on its ground
"$K" render.py reel.json faces                          # her face may not grow, shrink or jump
"$K" render.py reel.json sheet --step 10 --zones        # contact sheet
"$K" render.py reel.json sheet --from 60 --to 84 --step 1   # every frame of a transition
"$K" render.py reel.json preview                        # MP4 with captions and voice
"$K" render.py reel.json layers                         # ProRes per scene + ink.mov with alpha
"$K" resolve.py reel.json plan                          # then build --project "…" --name "…"
```

It needs macOS (Vision cut-outs, Helvetica Neue), Pillow, numpy and ffmpeg. If something is missing, `run.sh` says what to install. The render is parallel: 33 s of video take about a minute or less. Without a Mac, keep the look but draw it with your own tools, using the colours and timing helpers from `scripts/kit.py`, and say that the engine did not run.

`reel.json`: `voice`, `words` (JSON `[[start, end, word], …]` in seconds, transcribed from that voice file), `scenes` (each `type`, `a`, `b` in frames, optional `in` transition, its own fields), `captions`. A caption is either
- `{"a","b","live":"two lines\nat most"}`: on the host and b-roll, centred white slanted Bold with a soft shadow, or
- `{"a","b","lead":"What does it","accent":"actually take","italic":true,"ink":"white"|"ink"}`: on graphic scenes; Medium line, then a 1.2× Bold line stepped 26 px to the right. Optional `y`, `accent_ink`, `mark` (`arrow`, `under`, `ring` with `color` `inkred` or `lemon`).

The engine is a starting point, not a cage. If the script needs an image it does not have, write a new scene class in a copy of `scenes.py` from the same primitives (`burst`, `put`, `card`, `tornmask`, `mono`, `stroke`, `grain`) and the same timing helpers (`glide`, `out`, `held`). New scenes keep the reel from being a rerun; aim for two or three new ones per reel.

## Files

| File | Read it for |
|---|---|
| `scenes.md` | The scene types, their fields and good lengths, the transitions |
| `cuts.md` | Built examples of a reason for each cut, numbers for the size of a person |
| `host_and_art.md` | What the host footage needs, and new art |
| `do_and_dont.md` | What works in this look and what doesn't |
| `qa.md` | The checks before showing |
| `resolve.md` | The editable DaVinci timeline and the Text+ values |
| `sound.md` | Voice and music |
| `example_reel.json` | A complete reel as a pattern |
| `prompt_photographers.txt`, `prompt_meadow_props.txt` | The prompts behind the art in `assets/` |
