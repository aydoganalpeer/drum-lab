"""Başlangıç lessons (spec 6, Alper 15 Dec 2026): Lesson 1, posture and kit setup.

- the topic 'baslangic' is first in Teknik ve rudimentler, marked "Önce bu", and lists its three lessons in order; the
  posture lesson opens, the two not yet built say "Yakında"; the kid home page has its card
- the posture lesson is a stepper of 10 drawings: Önceki/Sonraki and the dots move through it, every step draws (the
  canvas is not empty) without errors, and the texts follow the language
- the drawing is textbook (measured on the 3D model the steps draw): hips above the knees, knee 95–115°, the trunk upright
  (back 5–12° from vertical), the snare head 1–2.5 in above the top of the thigh, the hi-hat 7–9 in above the snare,
  the elbow 90–110° at the strike, the feet on the pedals (the kick under the right foot, the hi-hat pedal under the
  left, symmetric within 1.5 in), the trunk turns ±35° in the turning step and the feet come off the pedals in the
  balance test while the seat stays
- Lesson 2, the pedals (bass drum and hi-hat): 8 drawings; heel up (the heel 2–4 in above the heel plate) and heel down
  (the heel on the plate); the leg lifts before a stroke and the board is down at the note; release lets the beater off
  the head at once, bury keeps it there; the hi-hat pedal closes and opens, and in "2 and 4" closes only on 2 and 4;
  under it two play-along exercises whose feet follow the player: the beater on the head and the hi-hat closed at their
  notes, off between them
- Lesson 3, holding the sticks and the basic stroke (Alper 15 Dec: before Moeller): 9 drawings; the clean stroke comes
  back up high after it touches the head, pressing keeps it on the head, squeezing lets it bounce only a little; the
  hand step shows loose and tight in turn; under it R L R L quarter notes with the figure: the stick on the head at its
  notes and up high between them"""
import math
from playwright.sync_api import sync_playwright
from common import EX, Report, launch, page, server

HOOK = ("window.__dl2D=1;window.__ls=[];window.__dlLes=(i,st,m,K)=>{window.__kit=K;__ls.push({i,t:performance.now(),yaw:m.yaw,rest:m.rest,legs:m.legs&&{R:m.legs[1],L:m.legs[-1]},R:m.R&&m.R['1'],Lh:m.R&&m.R['-1'],"
        "beat:m.beat,sp:m.special||null,tight:m.info&&m.info.tight,stroke:m.stroke&&{h:m.stroke.h,hit:m.stroke.hit},strokeL:m.strokeL&&{h:m.strokeL.h,hit:m.strokeL.hit},feet:m.feet&&{R:{p:m.feet[1].p,heel:m.feet[1].heel,plate:m.feet[1].b.at(1.2,.35)},L:{p:m.feet[-1].p}}})};"
        "window.__pd=[];window.__dlPed=(u,a,c)=>__pd.push([u,a,c]);")


def ang(c, a, b):
    u = [a[k] - c[k] for k in range(3)]; v = [b[k] - c[k] for k in range(3)]
    d = sum(u[k] * v[k] for k in range(3)) / math.dist(a, c) / math.dist(b, c)
    return math.degrees(math.acos(max(-1, min(1, d))))


def run():
    R = Report('Başlangıç: oturuş dersi (çizim, adımlar, ölçüler)')
    tops = [t for t in EX['topics'] if t['cat'] == 'rudiment']
    R.check(tops[0]['id'] == 'baslangic' and tops[0].get('first'), 'Başlangıç Teknik’in ilk konusu, "Önce bu"')
    R.check(tops[0].get('lessons') == ['oturus', 'bas-davul-teknigi', 'baget-tutusu'], 'konu üç dersi sırayla listeliyor')
    errs = []
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, HOOK, errors=errs, scale=1)
        pg.goto(url + '#d-baslangic'); pg.wait_for_selector('.tsteps')
        items = pg.eval_on_selector_all('.tsteps li > *', 'e=>e.map(x=>[x.tagName,x.getAttribute("href"),x.textContent])')
        R.check([i[1] for i in items] == ['#t-oturus', '#t-bas-davul-teknigi', '#t-baget-tutusu'],
                f'konu sayfası: üç ders de açık ({[i[1] for i in items]})')
        R.check(pg.locator('.first').count() == 1, 'konu sayfasında "Önce bu"')

        pg.goto(url + '#t-oturus'); pg.wait_for_selector('.lescv'); pg.wait_for_timeout(400)
        n = pg.locator('.lesdots button').count()
        R.check(n == 10, f'oturuş dersi 10 adım ({n})')
        R.check(pg.locator('.lesnav button').first.is_disabled(), 'ilk adımda "Önceki" kapalı')
        pg.locator('.lesnav button').nth(1).click(); pg.wait_for_timeout(200)
        R.check(pg.locator('.lestx h3').text_content().startswith('2 · '), 'Sonraki: 2. adım')
        seen, blank = {}, []
        for i in range(n):
            pg.locator('.lesdots button').nth(i).click(); pg.wait_for_timeout(250 if i not in (6, 8) else 3200)
            st = pg.evaluate('__ls.filter(x=>x.i==%d)' % i)
            seen[i] = st
            px = pg.evaluate("(()=>{const c=document.querySelector('.lescv'),g=c.getContext('2d'),d=g.getImageData(0,0,c.width,c.height).data;let n=0;for(let k=0;k<d.length;k+=4*37)if(Math.abs(d[k]-27)+Math.abs(d[k+1]-27)+Math.abs(d[k+2]-31)>30)n++;return n/(d.length/4/37)})()")
            if px < .05: blank.append(i + 1)
        R.check(not blank, f'her adım çiziliyor (boş adım: {blank or "yok"})')
        R.check(pg.locator('.lesnav button').nth(1).is_disabled(), 'son adımda "Bitti", ileri yok')

        # measures on the model the steps drew
        m0 = seen[0][-1]; lr, ll = m0['legs']['R'], m0['legs']['L']
        knee = ang(lr['knee'], lr['hip'], lr['ankle'])
        R.check(lr['hip'][1] > lr['knee'][1] and 95 <= knee <= 115, f'kalça dizden yüksek, diz açısı {knee:.0f}°')
        sh = seen[2][-1]['R']['S']; hip = [0, lr['hip'][1], lr['hip'][2]]
        back = math.degrees(math.atan2(sh[2] - hip[2], sh[1] - hip[1]))
        R.check(5 <= back <= 12, f'gövde dik ve rahat: dikeyden öne {back:.1f}°')
        thigh = lr['knee'][1] + 2.9
        R.check(1 <= 0 - thigh <= 2.5, f'trampet derisi uyluğun {0 - thigh:.1f} in üstünde')
        el = seen[7][-1]['R']; elbow = ang(el['E'], el['S'], el['W'])
        R.check(90 <= elbow <= 110, f'vuruşta dirsek {elbow:.0f}°')
        rest = seen[0][-1]['R']
        R.check(seen[0][-1]['rest'] and abs(rest['W'][1] - (lr['knee'][1] + 2.9)) < 3, 'ilk adımlarda eller uyluklarda (baget yok)')
        hh = pg.evaluate('__kit.hh.c[1]')
        R.check(7 <= hh <= 9, f'hi-hat trampetin {hh:.1f} in üstünde')
        fr, fl = lr['ball'], ll['ball']
        kick, hhp = pg.evaluate('[__kit.kick.c[0],__kit.hh.c[0]]')
        R.check(abs(fr[0] - 9.4) < 1.5 and abs(abs(fl[0]) - fr[0]) < 1.5 and fl[0] < 0 and fr[1] < -19,
                f'ayaklar pedallarda, simetrik (sağ {fr[0]:.1f}, sol {fl[0]:.1f} in)')
        R.check(fr[2] > lr['knee'][2], 'ayak dizin biraz önünde')
        yaws = [abs(x['yaw']) for x in seen[6]]
        R.check(30 <= math.degrees(max(yaws)) <= 36, f'dönme adımında gövde ±{math.degrees(max(yaws)):.0f}° dönüyor')
        lift = max(x['legs']['R']['ball'][1] - fr[1] for x in seen[8])
        R.check(2 <= lift <= 6, f'denge testinde ayaklar {lift:.1f} in kalkıyor')

        # language
        pg.evaluate("document.querySelector('.langs button[data-l=en]').click()"); pg.wait_for_timeout(400)  # the header button (in the new look it sits in Settings)
        R.check(pg.locator('.lestx h3').text_content() == '1 · Throne height', 'İngilizce metin')
        pg.close()

        pedals(R, b, url, errs)
        grip(R, b, url, errs)
        kd = page(b, "localStorage.setItem('dp.mode',JSON.stringify('kid'));", errors=errs, scale=1)
        kd.goto(url + '#'); kd.wait_for_selector('.kcard')
        R.check(kd.locator('a.kcard[href="#d-baslangic"]').count() == 1, 'çocuk ana sayfasında Başlangıç kartı')
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


def pedals(R, b, url, errs):
    pg = page(b, HOOK, errors=errs, scale=1)
    pg.goto(url + '#t-bas-davul-teknigi'); pg.wait_for_selector('.lescv'); pg.wait_for_timeout(400)
    n = pg.locator('.les').first.locator('.lesdots button').count()
    R.check(n == 7, f'pedal dersi 7 adım: bırakma yok, tokmak gömülür ({n})')
    seen = {}
    for i in range(n):
        pg.locator('.les').first.locator('.lesdots button').nth(i).click(); pg.wait_for_timeout(250 if i < 2 else 4300)
        seen[i] = pg.evaluate('__ls.filter(x=>x.i==%d)' % i)
    up = seen[1][-1]['feet']['R']; hu = up['heel'][1] - up['plate'][1]
    R.check(2 <= hu <= 4, f'heel up: topuk tahtadan {hu:.1f} in yukarıda')
    dn = [f['feet']['R'] for f in seen[4]]; hd = max(abs(f['heel'][1] - f['plate'][1]) for f in dn)
    R.check(hd < .3, f'heel down: topuk tahtada (en çok {hd:.2f} in)')

    def at(fr, key, cond):
        return [f for f in fr if f['beat'] is not None and cond(f['beat'])]
    kick = seen[2]
    hit = at(kick, 'R', lambda b: b > 1.5 and (b % 1 < .012 or b % 1 > .993))
    mid = at(kick, 'R', lambda b: b > 1.5 and .6 < b % 1 < .85)   # buried after the note, up only for the next stroke
    R.check(hit and min(f['feet']['R']['p'] for f in hit) > .85 and max(f['feet']['R']['p'] for f in mid) < .05,
            f'kick: notada tahta aşağıda, sonraki vuruştan önce yukarıda ({len(hit)} kare)')
    kn = lambda f: f['legs']['R']['knee'][1]
    prep = at(kick, 'R', lambda b: b > 1.5 and .74 < b % 1 < .82)
    R.check(prep and hit and min(map(kn, prep)) - max(map(kn, hit)) > .6, f'vuruştan önce diz kalkıyor ({min(map(kn, prep or [hit[0]])) - max(map(kn, hit or [prep[0]])):.1f} in)')
    bury = at(seen[3], 'R', lambda b: b > 1.5 and .05 < b % 1 < .35)
    R.check(bury and min(f['feet']['R']['p'] for f in bury) > .95, 'göm: tokmak vuruştan sonra deride kalıyor')
    # the plain kick step and heel down bury too (Alper 20 Dec 2026: "beateri gömsünler, geri gelmesin")
    after = at(kick, 'R', lambda b: b > 1.5 and .05 < b % 1 < .3)
    R.check(after and min(f['feet']['R']['p'] for f in after) > .95, 'kick adımında da tokmak vuruştan sonra deride')
    hh = [f['feet']['L']['p'] for f in seen[5]]
    R.check(max(hh) > .99 and min(hh) < .01, 'hi-hat pedalı kapanıyor ve açılıyor')
    ch = seen[6]
    # beats 2 and 4 (b = 1, 3, 5…): for each one, the frame nearest to it (a frame a hair before the beat, still closing, made
    # this flaky in WebKit, 17 Dec)
    near = {}
    for f in at(ch, 'L', lambda b: b > 2.5 and int(round(b)) % 2 == 1 and abs(b - round(b)) < .012):
        k = int(round(f['beat']))
        if k not in near or abs(f['beat'] - k) < abs(near[k]['beat'] - k): near[k] = f
    on = list(near.values())
    off = at(ch, 'L', lambda b: b > 2.5 and int(round(b)) % 2 == 0 and abs(b - round(b)) < .1)
    R.check(on and off and min(f['feet']['L']['p'] for f in on) > .85 and max(f['feet']['L']['p'] for f in off) < .05,
            f'2 ve 4: hi-hat yalnız 2’de ve 4’te kapanıyor ({len(on)}/{len(off)} kare)')

    # play-along: kick on 1 and 3, the hi-hat foot on 2 and 4
    R.check(pg.locator('.les.lesl').count() == 2, 'iki birlikte çalma figürü')
    fig = pg.locator('figure.fig').nth(1); fig.scroll_into_view_if_needed()
    fig.locator('button.play').first.click(); pg.wait_for_timeout(9000); fig.locator('button.play').first.click()
    pd = pg.evaluate('__pd'); i0 = next((k for k, x in enumerate(pd) if x[0] >= .5), len(pd)); pd = pd[i0:]  # from the first half beat on (the loop starts again at 0)
    bad = []
    d4 = lambda u, n: min(abs(u % 4 - n), abs(u % 4 - n - 4), abs(u % 4 - n + 4))
    for note, col, other, lim, air in ((1, 2, 0, .4, .8), (3, 2, 2, .4, .8)):
        near = [x for x in pd if d4(x[0], note) < .12]
        far = [x for x in pd if d4(x[0], other) < .05]
        lo = min(near, key=lambda x: x[col]) if near else None
        if not lo or lo[col] > lim or d4(lo[0], note) > .05: bad.append(f'{note + 1}: değmiyor')
        if far and min(x[col] for x in far) < air: bad.append(f'{other + 1}: havada değil')
    # the kick buries: on the head at 1 and 3 and for a while after; up only to strike again, just before the next note
    for note in (0, 2):
        on = [x for x in pd if 0 <= ((x[0] - note) % 4) < .5]
        rise = [x for x in pd if .25 < ((note - x[0]) % 4) < .45]
        if not on or max(x[1] for x in on) > 1.0: bad.append(f'{note + 1}: tokmak deride kalmıyor')
        if not rise or max(x[1] for x in rise) < 2.0: bad.append(f'{note + 1}: vuruştan önce kalkmıyor')
    R.check(len(pd) > 100 and not bad, f'birlikte çalma: tokmak 1 ve 3’te deride kalıyor (vuruştan önce kalkar), hi-hat 2 ve 4’te kapalı, aralarda açık ({len(pd)} kare) {bad}')
    pg.close()


def grip(R, b, url, errs):
    pg = page(b, HOOK + "window.__an=[];window.__arm=[];window.__dlAnim=(u,r,l,a)=>{__an.push([u,r,l]);if(a)__arm.push(a.R)};", errors=errs, scale=1)
    pg.goto(url + '#t-baget-tutusu'); pg.wait_for_selector('.lescv'); pg.wait_for_timeout(400)
    dots = pg.locator('.les').first.locator('.lesdots button'); n = dots.count()
    R.check(n == 9, f'tutuş dersi 9 adım: üç tutuş yok ({n})')
    seen, blank = {}, []
    for i in range(n):
        dots.nth(i).click(); pg.wait_for_timeout(300 if i not in (4, 5, 6, 7, 8) else 4800 if i == 4 else 3400)
        seen[i] = pg.evaluate('__ls.filter(x=>x.i==%d)' % i)
        px = pg.evaluate("(()=>{const c=document.querySelector('.lescv'),g=c.getContext('2d'),d=g.getImageData(0,0,c.width,c.height).data;let n=0;for(let k=0;k<d.length;k+=4*37)if(Math.abs(d[k]-27)+Math.abs(d[k+1]-27)+Math.abs(d[k+2]-31)>30)n++;return n/(d.length/4/37)})()")
        if px < .04: blank.append(i + 1)
    R.check(not blank, f'her adım çiziliyor (boş adım: {blank or "yok"})')
    tt = {f['tight'] for f in seen[4]}
    R.check(tt == {True, False}, 'sıkma adımı: gevşek ve sıkı sırayla')

    def after(fr, a, b2):
        return [f['stroke']['h'] for f in fr if f['stroke'] and f['stroke']['hit'] is not None and a <= f['stroke']['hit'] < b2]
    full, press, tight = after(seen[5], .3, .45), after(seen[7], .05, .5), after(seen[8], .05, .5)
    # "always the centre, the same spot": both hands, one after the other, the tips land in the target in the middle
    # the frames right after the hit (the stick leaves the head fast, as a real rebound: 2 in within 30 ms)
    hitR = [f['R']['tip'] for f in seen[6] if f['stroke'] and f['stroke']['hit'] is not None and f['stroke']['hit'] < .03]
    hitL = [f['Lh']['tip'] for f in seen[6] if f['strokeL'] and f['strokeL']['hit'] is not None and f['strokeL']['hit'] < .03]
    off = [(x * x + z * z) ** .5 for x, y, z in hitR + hitL if y < 2.5]
    R.check(hitR and hitL and len(off) == len(hitR + hitL) and max(off) < 1.7,
            f'hep ortaya: iki el sırayla, uç ortadaki hedefte (en uzak {max(off or [9]):.1f} in, {len(hitR)}+{len(hitL)} vuruş)')
    R.check(full and min(full) > 6, f'temiz vuruş: değince geri sekiyor ({min(full or [0]):.1f} in)')
    # from the wrist, as drummers strike (motion capture: the elbow stays near 90 deg, the wrist does the work; Alper 20 Dec)
    import math
    def ang(a, o, b):
        u, v = [a[k] - o[k] for k in range(3)], [b[k] - o[k] for k in range(3)]
        return math.degrees(math.acos(sum(x * y for x, y in zip(u, v)) / math.dist(a, o) / math.dist(b, o)))
    fr = [f for f in seen[5] if f['R'] and f['stroke']]
    elb = [ang(f['R']['S'], f['R']['E'], f['R']['W']) for f in fr]
    wr = [ang(f['R']['E'], f['R']['W'], f['R']['tip']) for f in fr]
    hand = [f['R']['W'][1] for f in fr]
    R.check(fr and max(elb) - min(elb) < 8 and max(wr) - min(wr) > 35 and max(hand) - min(hand) < 1.2,
            f'vuruş bilekten: dirsek {max(elb or [0]) - min(elb or [0]):.0f}° oynuyor, bilek {max(wr or [0]) - min(wr or [0]):.0f}°, el {max(hand or [0]) - min(hand or [0]):.1f} in kalkıyor')
    R.check(press and max(press) < .1, 'bastırmak: baget deride kalıyor')
    R.check(tight and max(tight) < 2, f'sıkmak: az sekiyor (en çok {max(tight or [9]):.1f} in)')
    # play-along: R L R L quarter notes, full strokes
    fig = pg.locator('figure.fig').first; fig.scroll_into_view_if_needed()
    R.check(fig.locator('.moecv').count() == 1, 'dörtlüklerde birlikte çalan figür')
    fig.locator('button.play').first.click(); pg.wait_for_timeout(8500); fig.locator('button.play').first.click()
    arm = pg.evaluate('__arm')
    el = [ang(a['S'], a['E'], a['W']) for a in arm]; wy = [a['W'][1] for a in arm]; wr = [ang(a['E'], a['W'], a['tip']) for a in arm]
    R.check(arm and max(el) - min(el) < 10 and max(wy) - min(wy) < 1.5 and max(wr) - min(wr) > 40,
            f'dörtlük figürü de bilekten: dirsek {max(el or [0]) - min(el or [0]):.0f}°, bilek {max(wy or [0]) - min(wy or [0]):.1f} in kalkıyor, bilek açısı {max(wr or [0]) - min(wr or [0]):.0f}°')
    an = pg.evaluate('__an'); i0 = next((k for k, x in enumerate(an) if x[0] >= .5), len(an)); an = an[i0:]
    d4 = lambda u, n: min(abs(u % 4 - n), abs(u % 4 - n - 4), abs(u % 4 - n + 4))
    bad = []
    for note, col, other in ((0, 1, 1), (2, 1, 3), (1, 2, 2), (3, 2, 0)):
        near = [x for x in an if d4(x[0], note) < .1]; far = [x for x in an if d4(x[0], other) < .05]
        lo = min(near, key=lambda x: x[col]) if near else None
        if not lo or lo[col] > .6 or d4(lo[0], note) > .05: bad.append(f'{note + 1}: değmiyor')
        if far and min(x[col] for x in far) < 5: bad.append(f'{other + 1}: yukarıda değil')
    R.check(len(an) > 100 and not bad, f'dörtlükler: baget notasında deride, arada yukarıda ({len(an)} kare) {bad}')
    pg.close()


if __name__ == '__main__':
    run().show()
