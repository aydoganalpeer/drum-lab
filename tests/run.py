"""Drum Lab tests: run before every publish (SPEC.md). Nothing is published while one of them fails.

    python3 tests/run.py                 all tests, in Chromium and then in WebKit (Safari: every iPhone), about 7 minutes
    python3 tests/run.py --quick         data, pictures and two play runs, Chromium only: for content changes (song, text)
    python3 tests/run.py --approve-shots the current pictures become the approved ones (after a wanted visual change)
    DL_ENGINE=webkit python3 tests/run.py ...   one engine only

Needs Python with Playwright and Pillow, and npm (VexFlow is fetched once into tests/.cache)."""
import os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import test_ads, test_audio, test_letters, test_impfill, test_share, test_smooth, test_volume, test_basics, test_ui4, test_glitch, test_hum, test_data, test_drill, test_labels, test_moeller, test_play, test_shots, test_sync
from common import ENGINE

quick = '--quick' in sys.argv
t0 = time.time()
reports = [test_data.run()]
if '--approve-shots' in sys.argv:
    reports.append(test_shots.run(approve=True))
else:
    reports.append(test_shots.run())
reports.append(test_labels.run())
reports.append(test_letters.run())   # rhythm alphabet letter cards (25 Dec)
reports.append(test_impfill.run())   # improvised fills: bars only, spoken bar numbers (25 Dec)
reports.append(test_share.run())     # Send button on topic, exercise and lesson pages (25 Dec)
reports.append(test_drill.run())
reports.append(test_moeller.run())
reports.append(test_basics.run())
reports.append(test_audio.run())
reports.append(test_volume.run())   # drums, music, metronome volume (19 Dec)
reports.append(test_ads.run())   # a YouTube ad first: nothing before the song itself plays (20 Dec)
reports.append(test_smooth.run())   # pictures smooth on a stepped audio clock; 3D resolution follows the device (20 Dec)
reports.append(test_hum.run())
reports.append(test_ui4.run())   # the new look (preview, #tasarim)
if not quick:
    reports.append(test_sync.run())
    reports.append(test_glitch.run())   # Kural 1: the sound never goes, never late (3D, stalls, a failed file, audio stops)
reports.append(test_play.run(quick))
for r in reports: r.show()
bad = sum(r.failed for r in reports)
print(f"\n[{ENGINE}] {'HEPSİ GEÇTİ' if not bad else str(bad) + ' HATA: yayınlama'} ({time.time() - t0:.0f} s)")
if not quick and 'DL_ENGINE' not in os.environ:
    # the same tests in WebKit, the engine of every browser on an iPhone
    w = subprocess.run([sys.executable, __file__] + [a for a in sys.argv[1:]], env=dict(os.environ, DL_ENGINE='webkit'))
    bad += w.returncode
    print(f"\n{'HEPSİ GEÇTİ (Chromium ve WebKit)' if not bad else 'HATA VAR: yayınlama'} ({time.time() - t0:.0f} s)")
sys.exit(1 if bad else 0)
