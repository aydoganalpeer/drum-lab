"""Shared test setup: a local web server for the repo, VexFlow from a local copy (the page loads it from a CDN),
the fake YouTube player (ytmock.js) and a phone-sized browser with a slowed-down CPU."""
import contextlib, json, os, subprocess, sys, tarfile, time, io, socket
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / 'tests'
CACHE = TESTS / '.cache'
EX = json.load(open(ROOT / 'exercises.json'))
BY_ID = {e['id']: e for e in EX['exercises']}


def vexflow():
    """VexFlow 4.2.5 as the page uses it; fetched once from the npm registry into tests/.cache."""
    f = CACHE / 'vexflow-bravura.js'
    if not f.exists():
        CACHE.mkdir(exist_ok=True)
        subprocess.run(['npm', 'pack', 'vexflow@4.2.5', '--silent'], cwd=CACHE, check=True, stdout=subprocess.DEVNULL)
        with tarfile.open(CACHE / 'vexflow-4.2.5.tgz') as t:
            f.write_bytes(t.extractfile('package/build/cjs/vexflow-bravura.js').read())
    return f.read_text()


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0)); return s.getsockname()[1]


@contextlib.contextmanager
def server(root=None):
    port = free_port()
    p = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '-d', str(root or ROOT), '--bind', '127.0.0.1'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(.7)
    try:
        yield f'http://127.0.0.1:{port}/'
    finally:
        p.terminate()


# localStorage for every page: Turkish, the 12+ mode; tests add their own keys
BASE_INIT = "localStorage.setItem('dp.lang',JSON.stringify('tr'));localStorage.setItem('dp.mode',JSON.stringify('pro'));"


def page(browser, init='', cpu=1, phone=True, errors=None, scale=2):
    """A new page (own context) with VexFlow and the fake YouTube player routed in."""
    ctx = browser.new_context(**({'viewport': {'width': 390, 'height': 844}, 'device_scale_factor': scale,
                                  'is_mobile': True, 'has_touch': True} if phone else {'viewport': {'width': 1100, 'height': 900}}))
    pg = ctx.new_page()
    vf, mock = vexflow(), (TESTS / 'ytmock.js').read_text()
    pg.route('**/vexflow-bravura.js', lambda r: r.fulfill(body=vf, content_type='application/javascript'))
    pg.route('**/www.youtube.com/iframe_api', lambda r: r.fulfill(body=mock, content_type='application/javascript'))
    pg.route('**/i.ytimg.com/**', lambda r: r.abort())
    if errors is not None:
        pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(BASE_INIT + init)
    if cpu != 1:
        ctx.new_cdp_session(pg).send('Emulation.setCPUThrottlingRate', {'rate': cpu})
    return pg


def launch(p):
    return p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])


class Report:
    """Collects pass/fail lines; a test module returns one."""
    def __init__(self, name):
        self.name, self.lines, self.failed = name, [], 0

    def check(self, ok, what):
        self.lines.append(('OK  ' if ok else 'FAIL') + '  ' + what)
        if not ok: self.failed += 1
        return ok

    def note(self, what):
        self.lines.append('      ' + what)

    def show(self):
        print(f'\n== {self.name}: ' + ('geçti' if not self.failed else f'{self.failed} hata'))
        for l in self.lines: print('  ' + l)
