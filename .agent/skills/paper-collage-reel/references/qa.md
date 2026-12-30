# Checks before showing

1. `check` clean, `contrast` clean. A weak spot of 1-2 frames under a wipe is acceptable only if the wipe is dark on dark for that moment and moving the caption makes the next line late.
   `faces` clean: no `✗`. It measures her face in every second frame and at cuts between host scenes.
2. `sheet --step 10` beside `assets/look/final_1fps.jpg`: same density, same colours, nothing looks like a different designer.
   Then `sheet --step 11 --zones`: the Instagram mask is x 120-960, y 250-1600, and only x 120-845 below y 1135. Inside it: all text, ink marks (checked by `check`), faces, comment slips, the main photo card, phone, projector and its window, typewriter. Grounds, rays, film strips and side cards may bleed.
   Host captions sit at y 1290, under the microphone; not on it and not on the chin.
3. `sheet --step 1` over every transition, first 12 and last 6 frames of each scene: no empty frame, no leftover person, no jump, no element cut by its own edge.
4. Full-size stills of each scene: clean cut-out edges, natural face, card borders, no text collisions.
5. Watch the preview with sound: phrases switch on the spoken word (not later than 2 frames), the scene arrives with its phrase, music does not cover speech.
6. Text matches speech word for word; names and the CTA word are spelled correctly. Comments match their originals.
7. In Resolve: item count per track equals the plan, no gaps, end frame equals the voice, a short render matches the preview.
8. Ask yourself for each graphic scene: which words does it draw? No answer means cut to the host.
