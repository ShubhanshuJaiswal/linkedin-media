# usage: capture.py OUT.mp4 [start end] [--stills t1,t2,...] [--fps N]
import asyncio, base64, subprocess, sys, json, time, functools, http.server, threading, os
from playwright.async_api import async_playwright
args = sys.argv[1:]; fps = 24
if '--fps' in args: i = args.index('--fps'); fps = int(args[i+1]); del args[i:i+2]
stills = None
if '--stills' in args: i = args.index('--stills'); stills = [float(x) for x in args[i+1].split(',')]; del args[i:i+2]
os.chdir('/home/claude/work/web')
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(http.server.SimpleHTTPRequestHandler, directory='.'))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
async def main():
    D = json.load(open('data.json'))
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        pg.on('console', lambda m: print('console:', m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: print('pageerror:', e))
        await pg.goto('http://127.0.0.1:8765/index.html'); await pg.wait_for_function('window.READY === true', timeout=60000)
        await pg.evaluate('window.frame(0)'); await pg.wait_for_timeout(500)   # warm-up: fonts/textures ready before frame 0
        if stills:
            for t in stills:
                d = await pg.evaluate(f'window.frame({t})'); open(f"/home/claude/work/{os.environ.get('SD','stills')}/s_{t:07.2f}.jpg", 'wb').write(base64.b64decode(d.split(',')[1]))
            await b.close(); return
        out = args[0]; t0 = float(args[1]) if len(args) > 1 else 0; t1 = float(args[2]) if len(args) > 2 else D['duration']
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '25', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        n = int(round((t1 - t0) * fps)); st = time.time()
        for k in range(n):
            d = await pg.evaluate(f'window.frame({t0 + k / fps})'); ff.stdin.write(base64.b64decode(d.split(',')[1]))
            if k % 240 == 0: print(f'{k}/{n} frames, {k / max(1e-3, time.time() - st):.1f} fps', flush=True)
        ff.stdin.close(); ff.wait(); await b.close(); print('done', out, round(time.time() - st), 's')
asyncio.run(main())
