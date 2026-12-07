import asyncio, base64, functools, http.server, threading, os, sys
from playwright.async_api import async_playwright
os.chdir('/home/claude/work/web')
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8767), functools.partial(http.server.SimpleHTTPRequestHandler, directory='.')); srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto('http://127.0.0.1:8767/index.html'); await pg.wait_for_function('window.READY === true', timeout=60000)
        await pg.evaluate('window.NOHUD = true'); await pg.evaluate('window.frame(0)'); await pg.wait_for_timeout(500)
        for a in sys.argv[1:]:
            t, out = a.split(':'); d = await pg.evaluate(f'window.frame({t})'); open(out, 'wb').write(base64.b64decode(d.split(',')[1]))
        await b.close()
asyncio.run(main())
