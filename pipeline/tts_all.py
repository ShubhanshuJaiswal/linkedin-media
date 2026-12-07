import json, sys, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/work')
import os
SHORT = os.environ.get('SHORT') == '1'   # SHORT=1: voice script_short.py for the vertical Short
SCENES = __import__('script_short' if SHORT else 'script').SCENES
from kokoro_onnx import Kokoro
k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
SR = 24000; VOICE = "am_michael"; SPEED = 1.05 if SHORT else 0.95
GAP, SCENE_PAD, LEAD = (0.22, 0.45, 0.25) if SHORT else (0.42, 1.2, 0.15)
SFX = "_short" if SHORT else ""
audio = [np.zeros(int(LEAD*SR), np.float32)]; t = LEAD; timing = []
for s in SCENES:
    st = t; sent = []
    for i, line in enumerate(s["lines"]):
        import hashlib, os
        cp = "cache/" + hashlib.md5((line + SFX).encode()).hexdigest() + ".wav"
        if os.path.exists(cp): a = sf.read(cp, dtype="float32")[0]
        else:
            a, sr = k.create(line, voice=VOICE, speed=SPEED, lang="en-us"); assert sr == SR
            a = a.astype(np.float32)
            nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0]-240): nz[-1]+2400] if len(nz) else a
            sf.write(cp, a, SR)
        sent.append({"t": round(t, 3), "dur": round(len(a)/SR, 3), "text": line})
        audio += [a, np.zeros(int(GAP*SR), np.float32)]; t += len(a)/SR + GAP
    audio.append(np.zeros(int(SCENE_PAD*SR), np.float32)); t += SCENE_PAD
    timing.append({"id": s["id"], "start": round(st, 3), "end": round(t, 3), "sentences": sent})
    print(s["id"], round(t, 1), flush=True)
y = np.concatenate(audio + [np.zeros(int((1.2 if SHORT else 2.5)*SR), np.float32)])
sf.write(f"narration{SFX}.wav", y, SR)
json.dump({"duration": round(len(y)/SR, 3), "scenes": timing}, open(f"timing{SFX}.json", "w"), indent=1)
print("TOTAL", round(len(y)/SR, 1), "s")
