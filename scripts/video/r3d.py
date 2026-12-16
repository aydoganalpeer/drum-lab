"""Render the 3D frames of the Moeller video: python3 r3d.py OUT [scene[:step] ...]"""
import base64, http.server, json, os, sys, threading, functools
from playwright.sync_api import sync_playwright
D = os.path.dirname(os.path.abspath(__file__))   # serves r3d.html; js/ and media/ must sit next to it (links to the repo's)
P = json.load(open(f'{D}/poses.json')); out = sys.argv[1]
want = [a.split(':') for a in sys.argv[2:]] or [[n] for n in P['scenes']]
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=D)
class Q(h.func):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8792), functools.partial(Q, directory=D)); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 400, 'height': 300})
    pg.goto('http://127.0.0.1:8792/r3d.html'); pg.wait_for_function('window.done||window.err', timeout=120000)
    e = pg.evaluate('window.err||""')
    if e: sys.exit(e)
    pg.evaluate('c=>setup(c)', P['cfg'])
    for w in want:
        n, step = w[0], int(w[1]) if len(w) > 1 else 1
        sc = P['scenes'][n]; v = P['views'][sc['view']]; os.makedirs(f'{out}/{n}', exist_ok=True)
        for i in range(0, len(sc['R']), step):
            fn = f'{out}/{n}/{i:05d}.jpg'
            if os.path.exists(fn): continue
            st = dict(P['base'], R=sc['R'][i])
            d = pg.evaluate('([s,v])=>go(s,v)', [st, v])
            open(fn + '.part', 'wb').write(base64.b64decode(d.split(',', 1)[1])); os.replace(fn + '.part', fn)
        print(n, 'done', flush=True)
    b.close()
srv.shutdown()
