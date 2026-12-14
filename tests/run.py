"""Drum Lab tests: run before every publish (SPEC.md). Nothing is published while one of them fails.

    python3 tests/run.py                 all tests (about 4 minutes)
    python3 tests/run.py --quick         data, pictures and two play runs: for content-only changes (new song, text)
    python3 tests/run.py --approve-shots the current pictures become the approved ones (after a wanted visual change)

Needs Python with Playwright and Pillow, and npm (VexFlow is fetched once into tests/.cache)."""
import sys, time
sys.path.insert(0, __import__('os').path.dirname(__file__))
import test_data, test_play, test_shots, test_sync

quick = '--quick' in sys.argv
t0 = time.time()
reports = [test_data.run()]
if '--approve-shots' in sys.argv:
    reports.append(test_shots.run(approve=True))
else:
    reports.append(test_shots.run())
if not quick:
    reports.append(test_sync.run())
reports.append(test_play.run(quick))
for r in reports: r.show()
bad = sum(r.failed for r in reports)
print(f"\n{'HEPSİ GEÇTİ' if not bad else str(bad) + ' HATA: yayınlama'} ({time.time() - t0:.0f} s)")
sys.exit(1 if bad else 0)
