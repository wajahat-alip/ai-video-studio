# DaVinci Resolve

`resolve.py build` makes a new timeline in the **open** project: V1 host and footage, V2 motion, V3 ink, V4 lead and live text, V5 accents, A1 voice. Text is one Text+ per phrase, so it can be clicked and retyped. Add the comments, b-roll and music as separate items too: footage, b-roll and motion stay separate layers.

- Confirm with the person that their project may get a new timeline and pass its exact name. The script stops if another project is open, if Resolve is rendering, if the name is taken or if timelines are not 24 fps 9:16. It deletes only its own two temporary timelines.
- The project may have other defaults, such as 25 fps 1080p; the script gives the new timeline its own 24 fps 4K settings. Put `outdir` and the voice in a permanent folder, never in a temp folder.
- Speed changes are baked to ProRes by the script; `zoom_at` becomes Pan/Tilt. `music: [{src, a, b}]` puts ready-levelled files on A2. Slow pushes (`zoom: [from,to]`) are only printed as notes; set them by hand (Dynamic Zoom, eased).
- A "first version" for a before/after story: host in every scene, the same live captions, flat colour cards as `clip` scenes, no ink, no b-roll, no music.
- After any re-render use a new file name: replacing a file Resolve already holds breaks its decoding.
- Previous versions stay as numbered timelines. Never overwrite one.
- 4K master: timeline output 2160×3840, H.264 about 45 Mb/s or ProRes, 48 kHz. Motion layers are 1080×1920 like the originals and are scaled up; footage stays 4K.

Text+ values: Helvetica Neue; live captions Bold, Size .09, CharacterSpacing .974, LineSpacing .966, LineShearX −.09, centre y .43, shading element 3 as soft shadow (Opacity .72, offset −.048, softness 6). Headings: Medium about .135 and Bold or Bold Italic about .162, spacing .965, no shadow on flat grounds. No fades on titles: they switch on the phrase.
