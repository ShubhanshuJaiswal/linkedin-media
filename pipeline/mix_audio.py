import json, os, numpy as np, soundfile as sf, soxr, glob
SFX = '_short' if os.environ.get('SHORT') == '1' else ''   # SHORT=1: mix the Short (run build_data with SHORT=1 first)
SR = 48000
D = json.load(open('web/data.json')); N = int((D['duration']) * SR)
def load(p):
    a, sr = sf.read(p, dtype='float32', always_2d=True); a = a.mean(axis=1)
    return soxr.resample(a, sr, SR) if sr != SR else a
def db(x): return 10 ** (x / 20)
voice = load(f'narration{SFX}.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
vr = np.sqrt(np.mean(voice[np.abs(voice) > 1e-3] ** 2)); voice *= db(-20) / vr      # speech RMS ~ -20 dBFS
bed = load('sfx/bed.wav'); reps = int(np.ceil(N / len(bed))) + 1; bed = np.tile(bed, reps)[:N]
bed *= db(-41) / np.sqrt(np.mean(bed ** 2))
env = np.ones(N); f = int(3 * SR); env[:f] = np.linspace(0, 1, f); fo = int((2 if SFX else 5) * SR); env[-fo:] = np.linspace(1, 0, fo)
# gentle duck: bed a bit lower while speaking
sp = np.abs(voice); win = int(.3 * SR); k = np.convolve(sp, np.ones(win) / win, 'same'); duck = np.where(k > 0.01, db(-3), 1.0)
duck = np.convolve(duck, np.ones(int(.4*SR)) / int(.4*SR), 'same'); bed *= env * duck
fx = np.zeros(N)
W = [load(p) for p in sorted(glob.glob('sfx/whoosh_*.wav'))]; T = [load(p) for p in sorted(glob.glob('sfx/tick_*.wav'))]; P = [load(p) for p in sorted(glob.glob('sfx/pop_*.wav'))]
_tc = np.arange(int(1.1 * SR)) / SR
CHIME = (np.sin(2*np.pi*1568*_tc) * np.exp(-_tc*5) + .6*np.sin(2*np.pi*2093*_tc) * np.exp(-_tc*6.5) * (_tc > .07)).astype(np.float32)
CHIME[:int(.004*SR)] *= np.linspace(0, 1, int(.004*SR))
def put(snd, t, g, peak_align=False):
    s = snd * db(g) / (np.max(np.abs(snd)) + 1e-9)
    i = int(t * SR) - (int(np.argmax(np.abs(snd))) if peak_align else 0)
    if i < 0 or i >= N: return
    e = min(N, i + len(s)); fx[i:e] += s[:e - i]
n = 0
for j, s in enumerate(D['scenes']):
    meta = D['meta'][s['id']]; S = s['sentences']
    if j: put(W[j % len(W)], s['start'] + .05, -22, True); n += 1
    if meta['badge']: put(P[j % len(P)], s['start'] + .3, -24); n += 1
    for b, (si, txt) in enumerate(meta['bullets']):
        put(T[(j + b) % len(T)], S[min(si, len(S)-1)]['t'] + b * .12 + .05, -25); n += 1
    # open-loop cues: pop on each '?' pop, whoosh + pop on the mechanism card, soft pop on keyword captions, chime when a loop closes
    for (si, _, _) in meta.get('q', []): put(P[(j + si) % len(P)], S[min(si, len(S)-1)]['t'], -19); n += 1
    if meta.get('mech'):
        si = meta['mech'][0]; tm = max(S[si]['t'], (D['hook'] or {}).get('dur', 5) + .1 if j == 0 and D.get('hook') else 0)
        put(W[1], tm - .05, -19, True); put(P[0], tm + .1, -21); n += 2
    for si, k in enumerate(meta.get('kw', [])):
        if k and si < len(S) and not (j == 0 and si == 0): put(P[(si + j) % len(P)], S[si]['t'] + .12, -32); n += 1
    for si in meta.get('close', []): put(CHIME, S[min(si, len(S)-1)]['t'] + .05, -24); n += 1
    v = s['visual']
    if v == 'checklist':
        for i in range(len(s['params']['items'])): put(P[i % len(P)], S[min(len(S)-1, i+1)]['t'] - .2 + .25, -20); n += 1
    if v == 'loop':
        for i in range(3): put(P[i % len(P)], S[min(i+2, len(S)-1)]['t'] - .2, -20); n += 1
    if v == 'symptoms':
        items = s['params']['items']; t0, t1 = S[1]['t'], S[3]['t'] + S[3]['dur']
        for i in range(len(items)): put(T[i % len(T)], t0 + (t1 - t0) * i / (len(items) - 1) - .3 + .15, -24); n += 1
mix = voice + bed + fx
st = np.stack([mix, mix], 1).astype(np.float32)
sf.write(f'mix_raw{SFX}.wav', st, SR, subtype='PCM_24'); print('effects placed', n, 'peak', round(20*np.log10(np.abs(mix).max()), 1))
