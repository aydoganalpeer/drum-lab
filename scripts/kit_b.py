"""Drum sound B (Alper chose it, 14 Dec 2026): the whole kit from one recorded kit, Virtuosity Drums (Versilian Studios
and Karoryfer, CC0; the ride, crash and ride bell the app uses already come from it). Each sound is the library's own
mix of one stroke: kick mic + snare mic (close, centre) + overheads (stereo) + a little of the room (stereo), as its
"full kit" program sets them (close and overheads full, room off; a little room added here for a natural space).
Levels: each sound is set to the loudness (RMS of its first 100 ms) of the sound it replaces in sounds/ (TARGET), so the
balance Alper tuned stays and only the recordings change; strokes the app does not have yet take the level of their
nearest one. All files then share one headroom (written to sounds/b/kit.json, the player adds it back) so no file clips.
Velocity layers and two takes per stroke.
The kit has two toms: tom 1 is the high tom, tom 2 the high tom 3 semitones lower, the floor tom the low tom.

Writes sounds/b/*.mp3 (stereo, 44.1 kHz, 128 kb/s). Needs the library's samples (git clone of
github.com/sfzinstruments/virtuosity_drums, the files listed in NEED): python3 scripts/kit_b.py <library folder>"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

LIB = Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/sfzinstruments/virtuosity_drums') / 'Samples'
OUT = Path(__file__).resolve().parent.parent / 'sounds' / 'b'
SR = 48000
ROOM = .35
# name: (folder, sample stem after the mic prefix, seconds kept, pitch factor)
KIT = {
    'kick': ('kick', 'kick_snon_vl3_rr1', .8), 'kick-2': ('kick', 'kick_snon_vl3_rr2', .8),
    'kick-acc': ('kick', 'kick_snon_vl4_rr1', .8), 'kick-soft': ('kick', 'kick_snon_vl2_rr1', .8),
    'snare-acc': ('snare', 'snare_center_vl36', 1.0), 'snare-acc2': ('snare', 'snare_center_vl35', 1.0),
    'snare': ('snare', 'snare_center_vl27', 1.0), 'snare-2': ('snare', 'snare_center_vl26', 1.0),
    'snare-tap': ('snare', 'snare_center_vl18', .9), 'snare-tap2': ('snare', 'snare_center_vl17', .9),
    'snare-ghost': ('snare', 'snare_center_vl9', .7), 'snare-ghost2': ('snare', 'snare_center_vl10', .7),
    'snare-xs': ('snare', 'snare_crossstick_vl11', .6), 'snare-xs2': ('snare', 'snare_crossstick_vl10', .6),
    'hh-acc': ('hh', 'hh_closed_vl4_rr1', .5), 'hh-acc2': ('hh', 'hh_closed_vl4_rr2', .5),
    'hh-closed': ('hh', 'hh_closed_vl3_rr1', .5), 'hh-closed2': ('hh', 'hh_closed_vl3_rr2', .5),
    'hh-tap': ('hh', 'hh_closed_vl2_rr1', .45), 'hh-tap2': ('hh', 'hh_closed_vl2_rr2', .45),
    'hh-soft': ('hh', 'hh_closed_vl1_rr1', .4),
    'hh-open': ('hh', 'hh_open_vl3_rr1', 1.6), 'hh-half': ('hh', 'hh_half_vl3_rr1', 1.0), 'hh-pedal': ('hh', 'hh_pedal_vl2_rr1', .5),
    'tom-hi': ('htom', 'htom_center_vl12', 1.2), 'tom-hi2': ('htom', 'htom_center_vl13', 1.2),
    'tom-hi-acc': ('htom', 'htom_center_vl16', 1.2), 'tom-hi-soft': ('htom', 'htom_center_vl8', 1.0),
    'tom-mid': ('htom', 'htom_center_vl12', 1.3, 2 ** (-3 / 12)), 'tom-mid2': ('htom', 'htom_center_vl13', 1.3, 2 ** (-3 / 12)),
    'tom-mid-acc': ('htom', 'htom_center_vl16', 1.3, 2 ** (-3 / 12)), 'tom-mid-soft': ('htom', 'htom_center_vl8', 1.1, 2 ** (-3 / 12)),
    'tom-floor': ('ltom', 'ltom_center_vl12', 1.5), 'tom-floor2': ('ltom', 'ltom_center_vl13', 1.5),
    'tom-floor-acc': ('ltom', 'ltom_center_vl16', 1.5), 'tom-floor-soft': ('ltom', 'ltom_center_vl8', 1.3),
    'ride': ('ride', 'ride_ride_vl2_rr1', 2.2), 'ride-2': ('ride', 'ride_ride_vl2_rr2', 2.2), 'ride-acc': ('ride', 'ride_ride_vl3_rr1', 2.2),
    'ride-bell': ('ride', 'ride_bell_vl3_rr1', 2.2), 'ride-bell2': ('ride', 'ride_bell_vl3_rr2', 2.2),
    'crash': ('crash', 'crash_crash_vl3_rr1', 3.5), 'crash2': ('crash', 'crash_crash_vl3_rr2', 3.5), 'crash-soft': ('crash', 'crash_crash_vl2_rr1', 3.0),
}
MICS = [('kickmic', 1.0), ('snaremic', 1.0), ('oh', 1.0), ('room', ROOM)]
# the sound in sounds/ whose loudness each one takes: the same name, else the nearest stroke (dB added to it)
TARGET = {'kick-2': 'kick', 'kick-acc': 'kick', 'kick-soft': 'kick', 'snare-ghost2': 'snare-ghost', 'hh-closed2': 'hh-closed',
          'hh-acc2': 'hh-acc', 'hh-tap': 'hh-closed2', 'hh-tap2': 'hh-closed2', 'hh-half': ('hh-open', -10.5),
          'tom-hi2': 'tom-hi', 'tom-hi-acc': 'tom-hi', 'tom-hi-soft': 'tom-hi', 'tom-mid2': 'tom-mid', 'tom-mid-acc': 'tom-mid',
          'tom-mid-soft': 'tom-mid', 'tom-floor2': 'tom-floor', 'tom-floor-acc': 'tom-floor', 'tom-floor-soft': 'tom-floor',
          'crash-soft': 'crash2'}
NEED = sorted({f'{m}/{v[0]}/{m}_{v[1]}.flac' for v in KIT.values() for m, _ in MICS})


def load(p):
    x = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(x, np.float32).reshape(-1, 2)


def mix(folder, stem):
    parts = [load(LIB / m / folder / f'{m}_{stem}.flac') * g for m, g in MICS]
    n = max(len(p) for p in parts); out = np.zeros((n, 2), np.float32)
    for p in parts: out[:len(p)] += p
    return out


def level(x):
    """peak and RMS (dB) of the first 100 ms after the attack, of a mono mix"""
    m = x.mean(axis=1) if x.ndim == 2 else x
    pk = np.abs(m).max(); i = int(np.argmax(np.abs(m) > .05 * pk)); seg = m[i:i + SR // 10]
    return 20 * np.log10(np.abs(x).max()), 20 * np.log10(np.sqrt((seg ** 2).mean()))


def cur(name):
    x = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(OUT.parent / f'{name}.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return level(np.frombuffer(x, np.float32))[1]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = {}
    for name, (folder, stem, secs, *pf) in KIT.items():
        x = mix(folder, stem)
        x = x[:int(secs * SR / (pf[0] if pf else 1)) + 1]
        f = np.ones(len(x), np.float32); k = int(len(x) * .3); f[-k:] = np.linspace(1, 0, k) ** 2  # fade out the last 30 %
        raw[name] = (x * f[:, None], pf[0] if pf else 1)
    gains = {}
    for name, (x, _) in raw.items():
        t = TARGET.get(name, name); t, add = t if isinstance(t, tuple) else (t, 0)
        pk, rms = level(x); gains[name] = (cur(t) + add - rms, pk)
    head = max(0., max(g + pk for g, pk in gains.values()) + 1)     # one headroom for all: the loudest peak at -1 dB
    for name, (x, pf) in raw.items():
        tmp = OUT / f'{name}.f32'
        (x * 10 ** ((gains[name][0] - head) / 20)).astype(np.float32).tofile(tmp)
        af = f'asetrate={SR * pf:.0f},aresample=44100' if pf != 1 else 'aresample=44100'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', str(tmp), '-af', af,
                        '-b:a', '128k', str(OUT / f'{name}.mp3')], check=True)
        tmp.unlink()
    (OUT / 'kit.json').write_text(json.dumps({'headroom_db': round(float(head), 2)}) + '\n')
    size = sum(p.stat().st_size for p in OUT.glob('*.mp3'))
    print(f'{len(raw)} sounds, {size / 1e6:.2f} MB, headroom {head:.1f} dB')


if __name__ == '__main__':
    main()
