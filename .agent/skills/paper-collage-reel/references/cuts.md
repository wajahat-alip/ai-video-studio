# Size and cuts in the collage look

The general rules are in `SKILL.md`. Here are the numbers and the built examples.

The viewer watches the reel as one thought. Two things break it at once: a person who changes size for no reason, and a scene that starts as if the previous one never happened.

## Size of a person
- Full size from her first frame. No growing in, no popping, no shrinking out. Things around her (burst, stars, marks, props) do the arriving.
- A camera push on a person is one slow move, about 6-8 % over the whole scene. Never two at once (head growing and camera pushing multiplied to 1.5× in an early version).
- Cut heads with `cutouts.py`: it stores the eyes in the PNG and the engine keeps eye distance and position constant between poses. Never fit poses by the width of the cut-out.
- Host shots: one framing for the whole reel. Edited masters contain punch-ins, so take the picture from the uncut takes and set one `zoom` and `zoom_at`. If a jump in size is wanted, make it on a new thought and by more than 1.6×; 1.1-1.6× looks like a mistake.
- A picture in a window (projector, star) keeps its scale while the window grows.
- Neighbouring faces that rhyme (host → child → child) are set to one size: about 190 px here.
- Clips where the camera itself moves are fine; do not use a tiny figure followed by a close-up of the same person.

## Every cut answers "why this next?"
For each join write one of these in the plan. If none fits, reorder the scenes or cut to the host.

| Reason | Built example |
|---|---|
| The person stays, the world changes | carpet → question: head does not move, blue swallows the background (`star`, `keep`) |
| An object becomes the next world | red phone → red ground of the photo cards (`star`, `color: red`, `at` the phone) |
| A line of the new scene is the wipe | photo cards → drive: the edge that rises is the road (`diagonal`, `slope: 113`) |
| A window opens fully | drive → spin: the star with her work grows to the whole frame (`portal`, `at` the window) |
| We look through something | spin → host: the camera turns its lens to us, she is in it (`iris`, `at` the lens) |
| Match cut on size and place | host → child: her face, then the child's face, same place, same size. "That feeling from childhood" (hard cut) |
| We follow a gaze | child at the telescope → castle on the right (`pan`) |
| Words shown literally | "end of the day" → sunset; "share more" → filming herself; "approach my projects" → at work on set |
| The previous thing continues | sheet from the typewriter → torn paper → film strips with the same shots; projector window → the door she opens, already moving |
| Back to the honest face | after a graphic or b-roll idea is finished, hard cut to the host |

Also:
- The captions read alone, top to bottom, must be the speech, whole sentences in order. A tour of scene types with phrases picked to fit is a demo, not a reel. If there is no new speech for a sample, cut the sample to an existing voice.
- **Time captions and scenes from the words of the very audio file in the reel.** The SRT of a later trim made every caption after 20 s run 8-33 frames early, and it looked like mistakes. Run `words.py` on the clean voice first: recognition glues pauses to the next word. Put the result in `words` and `check` compares them.
- The offer and the call to action are said by her face on screen, not over someone walking away.
- A window or print never grows over a caption: the line ends first, or moves above it.
- Join two takes in a pause, on the frame where the poses match best (compare them pixel by pixel); a jump in the middle of the CTA reads as a glitch.
- Lips match everywhere she speaks, including the driver in `drive`: cut the bust from the take of that very phrase.
- Hide a jump cut inside her speech under b-roll; keep only those that look like a small nod.
- Clips from an edited master often begin with 2-4 frames of the neighbouring shot; `check` finds them.
- Nothing leaves the frame empty before the next scene is there.
