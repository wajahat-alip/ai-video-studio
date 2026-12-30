# Generated shots

Read this when the person wants generated shots, or when the finished short would clearly win from one.

## What to generate, and what not

Good: the hook from a vantage nobody could film; a second and third angle of the speaker in **the same place, same clothes, same light**; an action that is exactly the word (a hand takes a sheet out of a typewriter); one world around the speaker if the piece is about it.

Not: the speaker in an invented past or costume, real people of today who did not agree, documents, results or news that never existed, a text or a screen inside the picture (it comes out as nonsense; type is made in the edit). Generate a likeness only of the speaker, and only when the speaker (or the person who has the right) asked for it. The clothes and the face stay as they are in the recording.

3-6 clips of 4-5 s are plenty for 30 s. The real recording stays the backbone.

## The list first

One message, a line each, then wait:

> 1. Hook, 0-2.2 s, "Turns out creativity is not random": from the eyes of the canvas, a painter's brush comes at us, she looks over his shoulder. Speaks. 5 s, 4K – price
> 2. …

Take the price from the generator, not from memory. Say how many takes the price is for. Start after the yes; do not start others "while we are at it". A better idea later is a new line on a new list.

## The references

- `short.py stills <project>` makes four sharp pictures of the speaker. Choose the ones with the face from the front and one with the clothes. If the generator works better with a character sheet, make one from them first (face, three-quarter, clothes; plain grey ground).
- For a shot that speaks: `short.py take <project> HOOK 0 104` cuts exactly that piece of the recording with its sound into `work/take_HOOK.mp4`. This video is the only source of speech. Do not add the audio as a second reference: the lips begin to follow two masters.
- Take the piece a little longer than needed, 6-10 frames on both sides, from the middle of a phrase to the middle of a phrase if the generator needs at least 4 s.
- A reference of the lens look (a short clip with the wanted optics) helps if there is one; give it only that role.

## The prompt

With Seedance through the Higgsfield tools these settings were accepted: model `seedance_2_6`, mode `omni_reference`, `4k`, `9:16`, bitrate high, sound on, 4-5 s; pictures as `image_references`, the take as `video_references`. If the names have changed, ask the tool for its models and take the best quality it has; do not quietly take a smaller one. If the computer has a prompt skill for this generator, use it and keep the rules below.

```
REFERENCES
R1 @image1: the speaker. Take the face, hair, make-up, clothes from here. Nothing of its background.
R2 @video1: the real take. Take the words, the timing of the lips, the pauses, head movements and breath from here, completely. Do not take its angle or framing.

CRITICAL
C1 The lips follow @video1 from the first to the last word: "<the exact words>". No other words, no added sentence.
C2 Exactly one <speaker>. Same clothes as in @image1, unchanged.
C3 The upper third of the frame stays calm <sky / wall>: titles will stand there.

SCENE  <the place of the recording in one or two sentences: ground, background, objects, hour, weather>
FORMAT one continuous shot, <N> seconds, vertical 9:16

SHOT
START   <what is in the frame at the first moment: who is where, how large, what is in the hands. Already in motion.>
ACTION  <one main action in verbs, one small second one>
LINE    <speaker> says, as in @video1: "<the exact words>"
OPTICS  <wide / normal / long, what is near the lens and how large>
CAMERA  <one move, how far, where it ends; or: it stands still>
LIGHT   <where the sun or lamp is, how it falls on the face>
END     <the last picture; the movement goes on into the cut>

STYLE   live action, the same colours and contrast as the recording, natural skin
AUDIO   the voice of @video1 and the sounds of the place. No music.
CONSTRAINTS no subtitles, no text, no logos
```

Say what is there, not what should not be there; the few negatives above are the ones that work. Put the size into things ("the brush fills the left third"), not adjectives. An unusual vantage is described by where the camera **is** ("the camera is the canvas, 30 cm from the brush"), not by its name.

## When the clips are there

1. `short.py add <project> HOOK <file> --note "generated, from the canvas"`. Look at a sheet of it first (`ffmpeg … fps=2,tile`): right person, clothes, hands, number of people, nothing invented in the face. A clip with a strange face is not used, however good the rest is.
2. `short.py repair <project> HOOK` – generators repeat frames and have their own frame rate; that is the stutter everyone sees and nobody can name.
3. `short.py lips <project> HOOK` – finds out which clip frame belongs to which word and writes 2-6 time keys. It tells how far the lips are off. Up to 0.08 s is not seen; more than 0.12 s: use only the good part, a wide size, or another take. Never pull a clip to under 0.8 of its speed.
4. In the plan: `a = s.shot('HOOK', …)` for a clip that speaks (the measured lips are used), `s.shot('TYPEWRITER', frm=12)` for one that does not. The sound of the clip is never used: the voice is always the recorded one.
5. The clip's end is weaker than its beginning; give the cut before the last half second. Show another piece of a clip the second time, not the same one.

The colours of clips and recording come together through the `look` of the project. If one clip still stands out, say so rather than bending all others to it.
