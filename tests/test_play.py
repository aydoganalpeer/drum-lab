"""Play test (spec: değişmez 1 ses zamanında, 3 kasma yok, 4 nota ile ses aynı).

The heaviest songs are played on a phone-sized page with the CPU slowed down 6 times (an older phone), across a
section change, in "Sadece davul" and in "Şarkıyla" mode (fake YouTube player). Measured:
- every sound the app starts: how far ahead of its time it was handed to the audio device (late = negative)
- every animation frame: gaps longer than 100 ms are a visible stall (the first second after Play is not counted)
- in "Sadece davul": the drum hits played, step by step, against what is written in exercises.json"""
import json, re, statistics
from playwright.sync_api import sync_playwright
from common import BY_ID, ENGINE, Report, launch, page, server

CPU = 6
FRAME_MAX = 100  # ms
# exercise, mode, section to start from (the next one is long, so the change is a heavy one), seconds to play
CASES = [
    ('smoke-on-the-water', 'drums', 'Nakarat 2', 18),
    ('smoke-on-the-water', 'song', 'Nakarat 2', 18),
    ('back-in-black-full', 'song', 'Nakarat 2', 16),
    ('billie-jean-full', 'drums', 'Klavye', 16),
    ('vultures-full', 'song', 'Giriş tekrar', 16),
    ('sweet-child', 'drums', 'Ara', 12),        # ride bell on the beats
    ('sweet-child', 'drums', 'Köprü 1', 12),    # cross-stick on 2 and 4
    ('scar-tissue', 'drums', 'Nakarat 2', 14),  # swung 16ths: the e and the a a third of a 16th late
]
# strokes with their own recordings: (drum, code) -> the sound files that must play for them
OWN = {('RD', 12): 'ride-bell', ('SN', 13): 'snare-xs'}
QUICK = [CASES[0], CASES[1]]

INIT = """
localStorage.setItem('dp.songMode',JSON.stringify(%s));localStorage.setItem('dp.opts',JSON.stringify({sDrums:true,drums:true,count:true}));
window.__au=[];window.__fr=[];window.__lt=[];window.__hits=[];window.__snd=[];
for (const C of [AudioBufferSourceNode, OscillatorNode]) {const S0=C.prototype.start;C.prototype.start=function(t){const c=this.context;__au.push({h:(t||0)-c.currentTime,p:performance.now()});return S0.apply(this,arguments)}}
let last=0;function loop(n){if(last)__fr.push([n,n-last]);last=n;requestAnimationFrame(loop)}requestAnimationFrame(loop);
try{new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt.push([e.startTime,e.duration]))).observe({type:'longtask',buffered:true})}catch(e){}
window.__dlHit=(k,v,t)=>__hits.push([k,v,t]);  // the app calls this for every drum hit it schedules (test hook)
window.__dlSnd=n=>__snd.push(n);  // and this for every sound file it starts
"""
CODE = {'-': 0, '.': 0, ' ': 0, 'x': 1, 'X': 2, 'g': 3, 'o': 4, 'f': 5, 'd': 6, 'D': 7, 'F': 8, 't': 9, 's': 10, 'h': 11, 'b': 12, 'c': 13}
INS = ['SN', 'BD', 'HH', 'CR', 'FT', 'T1', 'T2', 'RD', 'HF']


def written(eid, sec_name):
    """The hits written in exercises.json from the start of a section on, in playing order: [(step, k, v)], steps per bar."""
    e = BY_ID[eid]
    li0 = next(i for i, l in enumerate(e['lines']) if l['name']['tr'] == sec_name)
    out, step, res = [], 0, None
    for l in e['lines'][li0:]:
        if l.get('sub') or l.get('ts') or l.get('road'): break   # another grid: the test plays less than this far
        prev = None
        for b in l['bars']:
            if b.get('sim') and prev is not None: b = prev
            n = b.get('mr') or 1
            r = max((len(b[k]) for k in INS if isinstance(b.get(k), str)), default=res)
            res = res or r
            for _ in range(n):
                if not b.get('mr') and not b.get('silent'):
                    for s in range(res):
                        for k in INS:
                            v = CODE.get((b.get(k) or '').ljust(res, '-')[s], 0)
                            if v and v not in (9, 10): out.append((step + s, k, v))
                step += res
            prev = b
    return out, res


def run(quick=False):
    R = Report(f'Çalma: zamanlama, kasma, nota = ses ' + (f'(işlemci {CPU} kat yavaş)' if ENGINE == 'chromium' else f'({ENGINE}, iPhone)'))
    with server() as url, sync_playwright() as p:
        b = launch(p)
        def play(eid, mode, sec, secs, errs):
            pg = page(b, INIT % ('true' if mode == 'song' else 'false'), cpu=CPU, errors=errs)
            pg.goto(url + '#e-' + eid)
            pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(1500)
            pg.get_by_role('button', name=re.compile('^' + re.escape(sec) + r'\s*\d')).first.click(); pg.wait_for_timeout(800)
            pg.evaluate('__fr.length=0;__lt.length=0;__au.length=0;__hits.length=0;__snd.length=0;window.__t0=performance.now()')
            pg.locator('button.play').first.click()
            pg.wait_for_timeout(int(secs * 1000))
            bpm = pg.evaluate("+(document.querySelector('.bv span')||{}).textContent||0")
            r = pg.evaluate('({fr:__fr.filter(x=>x[0]>__t0+1000),lt:__lt.filter(x=>x[0]>__t0),au:__au,hits:__hits,snd:__snd,t0:__t0})')
            pg.locator('button.play').first.click(); pg.close()
            return r, bpm
        for eid, mode, sec, secs in (QUICK if quick else CASES):
            errs = []
            r, bpm = play(eid, mode, sec, secs, errs)
            # the test computer is shared and now and then stalls on its own: a long frame is checked once more,
            # a real freeze in the app comes back every time
            again = ''
            if ENGINE == 'chromium' and max([g for _, g in r['fr']] or [0]) > FRAME_MAX:
                first = max(g for _, g in r['fr'])
                r, bpm = play(eid, mode, sec, secs, errs); again = f' (ilk denemede {first:.0f} ms, tekrar denendi)'
            gaps = [g for _, g in r['fr']]
            heads = [a['h'] * 1000 for a in r['au']]
            late = [h for h in heads if h < 0]
            name = f"{BY_ID[eid]['title']['tr'] if isinstance(BY_ID[eid]['title'], dict) else BY_ID[eid]['title']}, {'şarkıyla' if mode == 'song' else 'sadece davul'}, {sec} → sonrası"
            R.check(not late and len(heads) > 10, f'{name}: {len(heads)} ses, geç kalan {len(late)}' + (f' (en kötü {min(late):.0f} ms)' if late else f', en az pay {min(heads or [0]):.0f} ms'))
            mx = max(gaps or [0])
            at = ', '.join(f'{(t - r["t0"]) / 1000:.1f} s' for t, g in r['fr'] if g > FRAME_MAX)
            # frame times are a gate only in Chromium with its CPU slowed down: the WebKit here draws in software, far
            # slower than an iPhone, so there they are shown, not judged (the iPhone's own come from screen recordings)
            if ENGINE == 'chromium':
                R.check(mx <= FRAME_MAX, f'{name}: en uzun kare {mx:.0f} ms (sınır {FRAME_MAX}), 50 ms üstü {sum(g > 50 for g in gaps)} kare' + again + (f'; uzun kareler {at}' if at else ''))
            else:
                R.note(f'{name}: en uzun kare {mx:.0f} ms, 100 ms üstü {sum(g > 100 for g in gaps)} kare (bilgi)')
            if errs: R.check(False, f'{name}: sayfa hatası {errs[:2]}')
            if mode == 'drums' and r['hits']:
                exp, res = written(eid, sec)
                sub = res // 4
                dur = 60 / bpm / sub
                t0 = r['hits'][0][2]
                got = sorted((exp[0][0] + round((t - t0) / dur), k, v) for k, v, t in r['hits'])
                last = got[-1][0]
                want = sorted(x for x in exp if x[0] <= last)
                miss = [x for x in want if x not in got][:4]; extra = [x for x in got if x not in want][:4]
                R.check(got == want, f'{name}: çalınan {len(got)} vuruş notayla aynı' + ('' if got == want else f' — eksik {miss}, fazla {extra}'))
                # swung 16ths (ex.swing): the e and the a of each beat sound late by that much of a 16th, the rest on the grid
                sw = BY_ID[eid].get('swing') or 0
                if sw:
                    q = sub // 4
                    off = []
                    for k, v, t in r['hits']:
                        x = (t - t0) / dur; st = round(x); w = (exp[0][0] + st) % sub
                        off.append((x - st, w, sw * q if w % (2 * q) == q else 0))
                    bad = [(round(o, 3), w) for o, w, e in off if abs(o - e) > .06]
                    off = [(o, w) for o, w, e in off]
                    R.check(not bad and any(st % (2 * q) == q for _, st in off), f'{name}: swing — e ve a {sw:.2f} onaltılık geç, diğerleri yerinde' + (f' — sapan {bad[:4]}' if bad else ''))
                # a ride bell or a cross-stick sounds as itself: one of its own recordings for each, none for anything else
                for (k, v), f in OWN.items():
                    n_hit = sum(1 for kk, vv, _ in r['hits'] if (kk, vv) == (k, v)); n_snd = sum(1 for x in r['snd'] if x.startswith(f))
                    if n_hit or n_snd: R.check(n_hit == n_snd, f'{name}: {n_hit} {"ride çanı" if k == "RD" else "cross-stick"} vuruşu, {n_snd} kendi sesi ({f})')
        b.close()
    return R


if __name__ == '__main__':
    import sys
    run('--quick' in sys.argv).show()
