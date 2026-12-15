"""The sound stays on (Alper 15 Dec 2026: "the app's sound keeps going away").

- pressing play asks the system for media playback (navigator.audioSession 'playback'), so the iPhone's ringer switch
  does not mute the drums; where there is no audioSession on an iPhone, a silent <audio> loop plays instead
- when the system suspends or interrupts the audio while the page is open, it starts again by itself and the drums go
  on sounding; a touch also brings it back"""
from playwright.sync_api import sync_playwright
from common import EX, Report, launch, page, server

SPY = ("window.__ctx=[];(()=>{const A=window.AudioContext||window.webkitAudioContext;const W=function(...a){const c=new A(...a);__ctx.push(c);return c};"
       "W.prototype=A.prototype;window.AudioContext=W;window.webkitAudioContext=W})();"
       "window.__snd=0;window.__dlSnd=()=>{__snd++};window.__media=[];const P=HTMLMediaElement.prototype.play;"
       "HTMLMediaElement.prototype.play=function(){__media.push(String(this.src).slice(0,15));return P.call(this)};")
SESSION = "Object.defineProperty(navigator,'audioSession',{value:{type:'auto'},configurable:true});"
NOSESSION = "try{delete Navigator.prototype.audioSession}catch(e){};Object.defineProperty(navigator,'audioSession',{value:undefined,configurable:true});"
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1'


def run():
    R = Report('Ses açık kalıyor (iPhone sessiz düğmesi, kesintiden sonra)')
    ex = next(e for e in EX['exercises'] if e.get('cat') == 'temel' and not e.get('yt') and not e.get('anim') and not e.get('clip'))
    errs = []
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, SPY + SESSION, errors=errs)
        pg.goto(url + '#e-' + ex['id']); pg.wait_for_timeout(800)
        pg.locator('button.play').first.click(); pg.wait_for_timeout(1500)
        R.check(pg.evaluate('navigator.audioSession.type') == 'playback', 'çalınca ses oturumu "playback" (sessiz düğme davulu kısmaz)')
        n0 = pg.evaluate('__snd')
        pg.evaluate('__ctx[0].suspend()'); pg.wait_for_timeout(900)
        st = pg.evaluate('__ctx[0].state'); n0 = pg.evaluate('__snd'); pg.wait_for_timeout(3000); n1 = pg.evaluate('__snd')
        R.check(st == 'running', f'sistem sesi durdurunca kendiliğinden yeniden başlıyor ({st})')
        R.check(n1 >= n0 + 6, f've davul çalmaya devam ediyor (3 s içinde {n1 - n0} ses)')
        pg.locator('button.play').first.click(); pg.wait_for_timeout(300)
        pg.evaluate('__ctx[0].suspend()'); pg.wait_for_timeout(300)
        pg.locator('h1').first.click(); pg.wait_for_timeout(500)
        R.check(pg.evaluate('__ctx[0].state') == 'running', 'durmuşken bir dokunuş sesi geri getiriyor')
        pg.close()

        # an older iPhone: no audioSession; a silent loop keeps the media session
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, user_agent=IPHONE)
        q = page(b, SPY + NOSESSION, errors=errs, ctx=ctx)
        q.goto(url + '#e-' + ex['id']); q.wait_for_timeout(800)
        q.locator('button.play').first.click(); q.wait_for_timeout(1000)
        R.check(any(m.startswith('data:audio/wav') for m in q.evaluate('__media')), 'eski iPhone: sessiz döngü çalıyor')
        q.locator('button.play').first.click(); ctx.close()

        # a computer: nothing extra
        d = page(b, SPY + NOSESSION, phone=False, errors=errs)
        d.goto(url + '#e-' + ex['id']); d.wait_for_timeout(800)
        d.locator('button.play').first.click(); d.wait_for_timeout(800)
        R.check(not d.evaluate('__media'), 'bilgisayarda fazladan ses öğesi yok')
        d.close(); b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
