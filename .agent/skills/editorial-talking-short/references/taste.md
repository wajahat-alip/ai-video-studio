# Taste: what was accepted, what was thrown out, and why

This look was found in 23 versions of one short with an exacting person who looks at every frame. The left column was tried and turned down. Do not try it again without being asked.

| Turned down | Why | Instead |
|---|---|---|
| Thin white diagrams, arcs, arrows, drawn objects on the whole screen | "all the motion is cheap": it shows a drawing of the thought, not the thought | real pictures and big type that do something |
| Paper collage, torn edges, books and flip boards made in code | looks cheap beside real footage | straight cards with real pictures |
| A wall or grid of tiles, for the hook, the middle or the end | everyone has it; nothing is seen in it | six pictures around the head, or one picture large |
| Several rectangles sliding over each other as a transition | chaos without meaning | one camera move that connects two places, or a plain cut on a word |
| Strange zooms at cuts, whip, spin, flashes | asks for attention and gives nothing | the camera goes on in the same direction, or does not move |
| A zoom that ends in empty space | "what is this moving away for?" | something must be where the camera arrives |
| Whooshes on moves and transitions | every video has them | sound only for a thing that visibly happens: a click, a tick |
| Slowing or stretching footage to fill time | seen at once, it stutters | a shorter scene, or the same take goes on under the next words |
| Pauses between sentences | the energy falls out | silence never over 0.3 s |
| A random insert because it is time for one | "some inserts are not about it at all" | the insert shows exactly the word that is said, or there is none |
| Movement that decorates words | "more motion, but the explaining kind" | the movement is the meaning: a clock for waiting, a winding year for "back then" |
| Numbers directly on a busy photo in a pale colour | not readable | white on a darkened photo, or on the plate |
| Two or three bright colours | looks like a template | one: blue. The rest of the picture a little quieter than it was |
| Everything big | nothing is important any more | only the main words big, all others small near the head |
| Small captions at the bottom of the screen | the eye runs between face and text | captions beside the head, they move with it |
| Paintings or skies set behind the speaker | looks like a fake background | the real background; pictures as cards |
| Staged, generated scenes of the speaker in another time | "unreal, cheap" | the past is shown by archive photos, the speaker by the real recording |
| Too sharp zooms | hurts at full screen | never over 4-5 % in one frame, soft at both ends |

## Motion

- Big move from rest to rest: 20-25 frames, leaves slowly, arrives very softly (`REST`). A camera that carries a thought: 35-60 frames (`CAM`). Titles land in 9 frames, captions step up in 6 on twos: small things are quick, big things are calm.
- One scene, one idea, one move. When the title lands, the camera is nearly at rest.
- Where the speaker's hands or head move toward something, let the graphics answer there and then.
- Motion blur stays off; at these speeds it only makes the type dirty.

## Rhythm

- The picture changes on a word that carries weight, not in the middle of nothing.
- Sizes alternate: wide, close, picture, wide. Never twice the same framing in a row.
- A device works once. The second time it must mean something (the same frame at the end as at the beginning). Three times is a template.
- After three fast scenes one calm one: the speaker, close, no title.

## Type

Fonts are chosen from what is installed and has the letters of the language: a heavy grotesque, its regular, and a serif that is narrowed to 60 %. The reference pair is Alte Haas Grotesk and Analogia; both have no Cyrillic and are not included. `project.json > fonts` takes any other PostScript names (`title`, `small`, `serif`). Colours: `project.json > accent` (plate and word). If the person has a brand colour, use it for the plate and check that the serif is readable.

`look`: `quiet` calms strong colours a little and suits most recordings; `sky` turns blue sky and bright grass into muted tones, for a sunny day outside; `off` leaves the picture alone, for footage that is graded already.
