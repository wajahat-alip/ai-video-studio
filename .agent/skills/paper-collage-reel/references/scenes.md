# Scenes and transitions

Times are from the finished 53 s reel. `L` = scene length in frames. Common fields: `a`, `b`, `id`, `in`.
A clip field is `"file.mp4"` or `{"src","start","fx","fy","speed"}` (fx/fy choose the crop, 0-1).

| type | Phrase it translated | What happens | Fields | Good length |
|---|---|---|---|---|
| `red_carpet` | "Hi, I'm Kareema, and I am an AI creator" | Big colour head on her own black-and-white seated body, director's chair, two press photographers flashing, meadow sky. She is large from frame one, one slow push of about 6 % | `heads:[{img,at}]`, `body`, `body_x/y/w`, `head_y`, `head_w` (width on screen), `push`, `flashes`, `chair:false` | 60-75 |
| `question` | "the number one question people keep asking me" | Blue sun rays, floating talking head, four question marks popping 4 frames apart, red phone | `heads`, `marks_at`, `prop` (`phone`, `typewriter`, `projector`, `car` or file), `prop_at`, `symbol` | 70-90 |
| `photo_cards` | "what does it take to make a good AI film?" | Three live prints of her own work land on the beat, sparkles | `clips` ×3, `at` ×3, `top` | 65-80 |
| `drive` | "I look back at all the projects I've created" | Host drives a red convertible in, brakes, a starburst window flips through her work; the next scene opens out of that window, so `exit` is set past the end | `bust` (folder), `clips` ×1-3, `flip`, `exit`, `vehicle`, `wheels`, `bust_w` | 85-100 |
| `spin` | "all of those videos look completely different" | One film camera makes one turn, the printed ground changes every 4 frames | `words`, `order`, `hold`, `object`, `from`, `turn` (`from` 12, `turn` 53 ends with the lens facing us, for `iris`) | 70-85 |
| `paper` | "that feeling from childhood, that sense of curiosity" | Bone paper, archive cut-out, full size from the first frame, a red burst grows behind it with lemon rim, blue pencil stars; the second cut-out pushes the first out sideways while the burst stays | `subjects`, `swap`, `x`, `y`, `w` (one number or one per subject, so both faces match) | 45 per subject |
| `bloom` | "big imagination… lost in a story" | Black-and-white cut-out from a clip, then colour floods from its centre until it is the live clip | `clip`, `mask` (1080×1920 PNG alpha matching the clip's first used frame), `centre`, `flood` | 65-90 |
| `comments` | "making the viewer feel something is the key" | Real comments on black, name and avatar locked in place | `folder`, `first`, `hold`, `w`, `y` | 60-100 |
| `typewriter` | "from the first idea" | Red typewriter slides in and feeds out a sheet with a live photo | `clip`, `exit` | 50-60 |
| `projector` | "all the way to the final cut" | Two film strips, projector, its beam opens a window on the next shot; the window grows, the shot inside keeps its scale | `stills` ×6-10, `next`, `focus`, `fly` | 50-60 |
| `host`, `clip` | the honest lines | Footage. `zoom: 1.12` punches in, `[1, 1.06]` pushes slowly | `src`, `start`, `zoom`, `zoom_at` | 40-130 |

Transitions (`"in": {"type": …, "len": …}` on the new scene):
- `star` (10): a flat star swallows the frame, a second star inside it opens the next scene. `color`, `at`.
- `torn` (12): torn paper edge rises from below. `diagonal` (16): slanted paper wedge.
- `roll` (10): vertical push, like film in a gate.
- `portal` (14): lemon-rimmed star opens from a person (`at`: their back) into another world. The old figure must be fully inside the star; no leftover person at its edge.
- `iris` (14): round opening from a lens (`at`), we look through it at the host.
- `pan` (14): one sheet of paper, the camera slides to what the person is looking at (`side` 1 = right).
- `star` with `"keep": true`: the head stays on top in place, only the world behind changes.
- `diagonal` with `"slope": 113`: the wipe edge is the road of `drive`.
- none: hard cut. Use it between footage and after `bloom`. Use at most one of each wipe, never two in a row alike.

Details that took revisions:
- After `projector`, the next clip must continue the shot in the window: its `start` = the `next` start + (L − 17)/24. Otherwise there is a one-frame jump.
- `projector` captions sit at `y` 540, below the film strip, and end before the print starts to fly. `spin` captions sit at the dark foot, `y` about 1470. `comments` use `y` 920 with captions at about `y` 1290.
- Switch black/white caption ink when the wipe passes the text, usually 4-7 frames after the cut; `contrast` finds the frame.
- Head pictures change on spoken beats, 3-4 per scene. Choose open eyes and a mid-word mouth. Keep real proportions: enlarged eyes look unnatural.
- `drive`: everything on 24 fps. A 15 fps passenger in a 24 fps car read as jitter.
- `bust` needs a continuous take without punch-ins; the tool refuses ranges with a cut.
- `body` with a coat tail or bag beside it: `--keep 0.34 1`, then place with `body_x`, `body_w`.
- `bloom` mask: extract the clip's start frame, draw the silhouette as a polygon with a wavy torn bottom, overlay it in red on the frame and check before rendering.
- Photo cards, window and strips always show **her real work**, never stock footage.
