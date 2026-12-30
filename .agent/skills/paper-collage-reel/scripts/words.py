"""python words.py voice.wav words.json out.json : speech recognition glues a pause to the next word; move each start to where the sound really begins.
voice.wav is the clean voice without music, words.json is [[start, end, word], ...] in seconds."""
import sys, json, subprocess
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from kit import *
a = np.frombuffer(subprocess.run([ffmpeg(), '-v', 'error', '-nostdin', '-i', sys.argv[1], '-ac', '1', '-ar', '9600', '-af', 'highpass=f=150', '-f', 's16le', '-'], capture_output=True, check=True).stdout, '<i2').astype(float)
e = np.array([20 * np.log10(np.sqrt((a[i:i + 200] ** 2).mean()) + 1) for i in range(0, len(a) - 200, 200)]); quiet = e < (np.percentile(e, 10) + np.percentile(e, 70)) / 2 - 4; r = []; moved = 0
for s, t, w in json.loads(Path(sys.argv[2]).read_text()):
    i, j = int(s * 48), min(len(e), int(t * 48) + 3); run = 0; on = None
    for k in range(i, j):
        if quiet[k]: run += 1
        else:
            if run >= 4: on = k
            run = 0
    if on and on / 48 - s > .06: moved += 1; s = on / 48
    r.append([round(s, 3), round(max(t, s + .04), 3), w])
Path(sys.argv[3]).write_text(json.dumps(r, ensure_ascii=False)); print(moved, 'word starts moved past a pause')
