"""Picture test (spec: ekranda bozulma olmaması): key pages, phone size, compared with the last approved pictures
in tests/baseline/. A difference is not always a mistake (a change can be wanted): the test says which pages changed and
saves the new picture and a difference image in tests/.out/ to look at. `python3 tests/run.py --approve-shots` makes the
current pictures the new baseline."""
import os, shutil, sys
from pathlib import Path
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from common import ENGINE, Report, TESTS, launch, page, server

PAGES = [  # name, hash, what to do before the picture
    ('ana-sayfa', '', None),
    ('kutuphane', '#kutuphane', None),
    ('groove', '#e-beat-a', None),
    ('acik-hh', '#e-ohh-kick-3', None),
    ('okuma', '#e-oku-3-1', None),
    ('aksak', '#e-aksak-7-1', None),
    ('68', '#e-nem-68', None),
    ('yol-haritasi', '#e-isaret-ds-coda', None),
    ('sarki-bib', '#e-back-in-black-full', None),
    ('sarki-bj', '#e-billie-jean-full', None),
    ('sarki-sc', '#e-sweet-child', None),     # ride bell (intro)
    ('rehber', '#rehber', None),              # the notation key: drums and strokes
    ('atak', '#e-form-builder', None),
    ('teori', '#t-shuffle', None),
    ('harfler', '#e-alfabe-1', None),       # rhythm alphabet: letter cards (Harfler/Nota)
    ('dogacla', '#e-atak-dogacla', None),   # improvised fills: bars and beats only
    ('drill', '#drill-1', None),             # daily drill (its cards follow the date: fixed below)
    ('moeller', '#e-moe-du-r', None),        # the play-along figure (at rest)
    ('moeller-konu', '#d-moeller', None),    # topic page: patience box, video, steps
    ('moeller-hh', '#e-moe-grv', None),     # the figure on the hi-hat, groove (spec 5)
    ('baslangic', '#d-baslangic', None),     # topic with lessons (spec 6)
    ('oturus', '#t-oturus', None),           # posture lesson: the drawing stepper, step 1
    ('pedallar', '#t-bas-davul-teknigi', None),  # pedal lesson: step 1 and the two play-along feet figures
    ('tutus', '#t-baget-tutusu', None),       # grip lesson: the balance step, the quarter notes with the figure
    ('cocuk', '#cocuk', 'kid'),
    ('minik', '#minik', 'mini'),
]
BASE = TESTS / ('baseline' if ENGINE == 'chromium' else 'baseline-' + ENGINE)
OUT = TESTS / ('.out' if ENGINE == 'chromium' else '.out-' + ENGINE)
LIMIT = .002  # share of pixels that may differ (anti-aliasing noise)


def shoot(url, dest):
    dest.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = launch(p)
        for name, hsh, mode in PAGES:
            init = "window.__dlStill=1;window.__dl2D=1;localStorage.setItem('dp.songMode',JSON.stringify(false));" + (f"localStorage.setItem('dp.mode',JSON.stringify('{mode}'));" if mode else '')
            pg = page(b, init, scale=1)
            if hsh.startswith('#drill'): pg.clock.set_fixed_time('2026-12-15T12:00:00')
            pg.goto(url + hsh); pg.wait_for_timeout(2500)
            pg.add_style_tag(content='*{animation:none!important;transition:none!important;caret-color:transparent!important}')
            pg.screenshot(path=str(dest / f'{name}.png'), full_page=True)
            pg.close()
        b.close()


def run(quick=False, approve=False):
    R = Report(f'Görüntü (önceki onaylı sürümle, {ENGINE})')
    with server() as url:
        shoot(url, OUT)
    if approve or not BASE.exists():
        if BASE.exists(): shutil.rmtree(BASE)
        shutil.copytree(OUT, BASE, ignore=shutil.ignore_patterns('*-fark.png'))
        R.note(f'{len(PAGES)} sayfanın resmi yeni temel olarak kaydedildi')
        return R
    for name, hsh, _ in PAGES:
        a, b_ = BASE / f'{name}.png', OUT / f'{name}.png'
        if not a.exists(): R.check(False, f'{name}: temel resim yok'); continue
        A, B = Image.open(a).convert('RGB'), Image.open(b_).convert('RGB')
        if A.size != B.size:
            R.check(False, f'{name} ({hsh or "/"}): boyut değişti {A.size} → {B.size}'); continue
        diff = ImageChops.difference(A, B).convert('L').point(lambda v: 255 if v > 24 else 0)
        share = sum(diff.histogram()[255:]) / (A.size[0] * A.size[1])
        ok = share <= LIMIT
        if not ok: Image.composite(Image.new('RGB', A.size, (255, 0, 0)), B, diff).save(OUT / f'{name}-fark.png')
        R.check(ok, f'{name} ({hsh or "/"}): {share * 100:.2f}% piksel farklı')
    return R


if __name__ == '__main__':
    run(approve='--approve' in sys.argv).show()
