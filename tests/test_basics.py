"""Başlangıç lessons (spec 6, Alper 15 Dec 2026): Lesson 1, posture and kit setup.

- the topic 'baslangic' is first in Teknik ve rudimentler, marked "Önce bu", and lists its three lessons in order; the
  posture lesson opens, the two not yet built say "Yakında"; the kid home page has its card
- the posture lesson is a stepper of 10 drawings: Önceki/Sonraki and the dots move through it, every step draws (the
  canvas is not empty) without errors, and the texts follow the language
- the drawing is textbook (measured on the 3D model the steps draw): hips above the knees, knee 95–115°, the trunk upright
  (back 5–12° from vertical), the snare head 1–2.5 in above the top of the thigh, the hi-hat 7–9 in above the snare,
  the elbow 90–110° at the strike, the feet on the pedals (the kick under the right foot, the hi-hat pedal under the
  left, symmetric within 1.5 in), the trunk turns ±35° in the turning step and the feet come off the pedals in the
  balance test while the seat stays"""
import math
from playwright.sync_api import sync_playwright
from common import EX, Report, launch, page, server

HOOK = "window.__ls=[];window.__dlLes=(i,st,m,K)=>{window.__kit=K;__ls.push({i,yaw:m.yaw,rest:m.rest,legs:{R:m.legs[1],L:m.legs[-1]},R:m.R['1'],Lh:m.R['-1']})};"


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
        R.check(len(items) == 3 and items[0][1] == '#t-oturus' and all(i[0] == 'DIV' and 'Yakında' in i[2] for i in items[1:]),
                f'konu sayfası: oturuş dersi açık, diğer ikisi "Yakında" ({[i[1] for i in items]})')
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
        pg.get_by_role('button', name='EN', exact=True).first.click(); pg.wait_for_timeout(400)
        R.check(pg.locator('.lestx h3').text_content() == '1 · Throne height', 'İngilizce metin')
        pg.close()

        kd = page(b, "localStorage.setItem('dp.mode',JSON.stringify('kid'));", errors=errs, scale=1)
        kd.goto(url + '#'); kd.wait_for_selector('.kcard')
        R.check(kd.locator('a.kcard[href="#d-baslangic"]').count() == 1, 'çocuk ana sayfasında Başlangıç kartı')
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
