import json, os, sys
sys.path.insert(0, '/home/claude/work')
SHORT = os.environ.get('SHORT') == '1'   # SHORT=1: build data for the vertical Short (1080x1920)
SCRIPT = __import__('script_short' if SHORT else 'script'); SCENES = SCRIPT.SCENES
TIMING = 'timing_short.json' if SHORT else 'timing.json'
if os.path.exists(TIMING) and '--est' not in sys.argv:
    T = json.load(open(TIMING))
else:  # estimate for test renders
    t, sc = 0.6, []
    for s in SCENES:
        st, sent = t, []
        for l in s['lines']:
            d = len(l.split()) / 2.5; sent.append({'t': t, 'dur': d, 'text': l}); t += d + .38
        t += .9; sc.append({'id': s['id'], 'start': st, 'end': t, 'sentences': sent})
    T = {'duration': t + 2.5, 'scenes': sc}
for s, x in zip(T['scenes'], SCENES):
    s['visual'], s['params'] = x['visual'], x['params']
T['meta'] = {x['id']: {'badge': x['badge'], 'bullets': x['bullets'], 'warn': x.get('warn', False), 'q': x.get('q', []), 'mech': x.get('mech'), 'kw': x.get('kw', []), 'close': x.get('close', [])} for x in SCENES}
T['thumb'] = getattr(SCRIPT, 'THUMB', None)
T['credit'] = getattr(SCRIPT, 'CREDIT', None); T['creditScenes'] = getattr(SCRIPT, 'CREDIT_SCENES', [])   # 'Based on: <doc>, <vendor>' on redrawn diagrams
T['hook'] = None if SHORT else getattr(SCRIPT, 'HOOK', None)   # {'line1','line2','tag'?,'dur'?}: big on-screen hook for the first ~5 s
if SHORT: T['size'] = [1080, 1920]
json.dump(T, open('web/data.json', 'w'))
print('scenes', len(T['scenes']), 'duration', round(T['duration'], 1))
