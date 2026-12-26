"""Mırıldanma deney tezgâhı: bilinen ritim ve notalarla söylenmiş ses üretir (MBROLA: gerçek ses kayıtlarından çift-ses birleştirme).
Çıktı: out/<ad>.wav (48 kHz, tek kanal) + out/<ad>.json (doğrusu: nota başlangıcı, uzunluk, ses; tempo, gecikme, tık zamanları).
Kullanım: python3 gen.py [tohum]"""
import numpy as np, subprocess, json, os, sys, wave, tempfile
from scipy.signal import resample_poly, butter, sosfilt
SR = 48000; Q = 12; OUT = os.environ.get('BENCH_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---- ezgiler: (başlangıç tık, uzunluk tık, midi). 4/4, ölçü 48 tık. grid = en küçük adım ----
def mel(name, grid, notes, bars=2, den=4, num=4): return dict(name=name, grid=grid, notes=notes, bars=bars, num=num, den=den)
MEL = [
 mel('ceyrek', 12, [(0,12,57),(12,12,59),(24,12,60),(36,12,62),(48,24,64),(72,12,62),(84,12,60)]),
 mel('sekizlik', 6, [(0,6,57),(6,6,59),(12,12,60),(24,6,62),(30,6,60),(36,12,59),(48,6,57),(54,6,60),(60,6,64),(66,6,62),(72,24,60)]),
 mel('tekrar', 6, [(0,6,57),(6,6,57),(12,6,57),(18,6,60),(24,12,60),(36,6,60),(42,6,57),(48,6,57),(54,6,57),(60,12,62),(72,6,62),(78,6,62),(84,12,60)]),
 mel('senkop', 6, [(0,6,60),(6,12,62),(18,12,64),(30,6,62),(36,6,60),(42,18,57),(60,6,60),(66,12,62),(78,18,60)]),
 mel('onaltilik', 3, [(0,3,57),(3,3,59),(6,3,60),(9,3,62),(12,6,64),(18,3,62),(21,3,60),(24,6,59),(30,3,57),(33,3,59),(36,12,60),(48,3,64),(51,3,64),(54,6,62),(60,3,60),(63,3,62),(66,6,64),(72,24,62)]),
 mel('noktali', 3, [(0,18,57),(18,6,60),(24,9,62),(33,3,60),(36,12,59),(48,9,60),(57,3,62),(60,9,64),(69,3,62),(72,24,60)]),
 mel('uclu', 4, [(0,4,57),(4,4,60),(8,4,64),(12,12,62),(24,4,60),(28,4,62),(32,4,64),(36,12,65),(48,8,64),(56,4,62),(60,12,60),(72,24,57)]),
 mel('sus', 6, [(12,12,60),(24,6,62),(30,18,64),(60,6,62),(66,6,60),(72,12,57)]),
 mel('sicrama', 6, [(0,12,50),(12,12,62),(24,6,57),(30,6,66),(36,12,62),(48,12,50),(60,6,59),(66,6,62),(72,24,57)]),
 mel('yarimses', 6, [(0,12,60),(12,12,61),(24,12,60),(36,12,59),(48,6,60),(54,6,61),(60,6,62),(66,6,61),(72,24,60)]),
 mel('uzun', 6, [(0,36,57),(36,12,60),(48,42,62),(90,6,60)]),
 mel('dortbar', 6, [(0,12,57),(12,6,60),(18,6,62),(24,18,64),(42,6,62),(48,6,60),(54,6,60),(60,12,62),(72,18,57),(96,6,57),(102,6,60),(108,12,64),(120,6,65),(126,6,64),(132,12,62),(144,12,60),(156,6,59),(162,6,57),(168,24,57)], bars=4),
 mel('tekrar16', 3, [(0,3,60),(3,3,60),(6,6,60),(12,3,62),(15,3,62),(18,6,62),(24,6,64),(30,3,64),(33,3,64),(36,12,62),(48,6,60),(54,6,60),(60,3,62),(63,3,62),(66,6,62),(72,24,60)]),
]
# ---- hece biçimleri: (ünsüz, ünsüz süresi ms, ünlü) ----
SYL = {'na': [('n', 65, 'A')], 'da': [('d', 45, 'A')], 'la': [('l', 60, 'A')], 'du': [('d', 45, 'u')], 'ta': [('t', 70, 'A')],
       'daba': [('d', 45, 'A'), ('b', 50, 'A')], 'nani': [('n', 65, 'A'), ('n', 60, 'i')]}

def pitch_pts(f, dur, scoop, vib, det):
    """ünlü boyunca perde: girişte alttan kayma, sonra hafif vibrato ve gezinme"""
    n = max(2, min(12, int(dur / 0.03))); pts = []
    ph = rng.uniform(0, 6.28); wob = rng.normal(0, 6)
    for k in range(n + 1):
        t = dur * k / n; c = det + wob
        if scoop and t < 0.07: c -= scoop * 100 * (1 - t / 0.07)
        if vib and t > 0.18: c += vib * np.sin(ph + 6.28 * 5.6 * t) * min(1, (t - 0.18) / 0.15)
        pts.append((100 * k / n, f * 2 ** (c / 1200)))
    return pts

VC = 0.20  # MBROLA'ya verilen en uzun ünlü (sn). Uzun ünlüyü MBROLA esnetince giriş de yavaşlar; fazlası aşağıda tek perde dönemiyle sürdürülür.

def render(m, bpm, style, voice, on, scoop=1.0, vib=18, det=0.0, legato_gap=0.0):
    """on: her notanın (ünlü) başlangıcı saniye. Dönen: 48 kHz ses, başı t=0.
    Ünsüzler ve ünlünün girişi/çıkışı MBROLA'dan (gerçek çift-ses kayıtları); ünlünün ortası, kesilen yerdeki tek bir perde dönemi
    istenen perde eğrisiyle üst üste bindirilerek sürdürülür (söylenen nota gibi düz, vibratolu)."""
    sp = 60 / bpm / Q; lines = []; cur = 0.0; ccur = 0.0; V = []  # V: (sıkıştırılmış başlangıç, gerçek süre, sıkıştırılmış süre, f(t))
    def sil(d):
        nonlocal cur, ccur
        if d > 0.004:
            # uzun sessizliği böl: MBROLA "_-ünsüz" geçişini sessizliğin yarısına yayar, uzun sessizlikte ünsüzün ön sesi uzar
            if d > 0.09: lines.append(f'_ {(d-0.05)*1000:.1f}'); lines.append('_ 50.0')
            else: lines.append(f'_ {d*1000:.1f}')
            cur += d; ccur += d
    def vowel(ph, dur, pts):
        nonlocal cur, ccur
        xs = np.array([p / 100 * dur for p, _ in pts]); ys = np.array([f for _, f in pts]); o = np.argsort(xs); xs = xs[o]; ys = ys[o]; f = lambda tt: np.interp(tt, xs, ys)
        dc = min(dur, VC); h = dc / 2; q = [(0, f(0))] + [(100 * x / dc, y) for x, y in zip(xs, ys) if 0 < x < h][:5] + [(50, f(h))] + [(50.5, f(dur - h))] + [(100 * (x - dur + dc) / dc, y) for x, y in zip(xs, ys) if dur - h < x < dur][:5] + [(100, f(dur))]
        mono = []
        for p_, f_ in q:
            if not mono or p_ > mono[-1][0] + 0.2: mono.append((p_, f_))
        lines.append(f'{ph} {dc*1000:.1f} ' + ' '.join(f'{a:.1f} {b:.1f}' for a, b in mono)); V.append((ccur, dur, dc, f)); cur += dur; ccur += dc
    N = m['notes']; syl = SYL.get(style)
    if style in ('aa', 'mm'):
        ph = 'A' if style == 'aa' else 'u'  # mm: kapalı ağız mırıltısı = ünlü + alçak geçiren süzgeç (aşağıda)
        i = 0
        while i < len(N):
            j = i
            if style == 'aa':
                while j + 1 < len(N) and N[j + 1][0] == N[j][0] + N[j][1] and N[j + 1][2] != N[j][2]: j += 1
            t0 = on[i]; t1 = on[j] + N[j][1] * sp * (0.92 if j + 1 < len(N) and N[j + 1][0] == N[j][0] + N[j][1] else 0.95)
            if style == 'mm' and j + 1 < len(N): t1 = min(t1, on[j + 1] - 0.045)
            if style == 'aa' and j + 1 < len(N): t1 = min(t1, on[j + 1] - 0.06)
            t1 = max(t1, t0 + 0.06); sil(t0 - cur); dur = t1 - t0; pts = []
            for k in range(i, j + 1):
                a = on[k] - t0; b = (on[k + 1] - t0) if k < j else dur
                for (pc, fr) in pitch_pts(hz(N[k][2]), b - a, scoop if k == i else 0, vib, det):
                    tt = a + (b - a) * pc / 100
                    if k > i: tt = max(tt, a + 0.03)  # perde geçişi ~30 ms
                    pts.append((min(100, 100 * tt / dur), fr))
            vowel(ph, dur, pts); i = j + 1
    else:
        for i, (t, l, mi) in enumerate(N):
            c, cd, v = syl[i % len(syl)]; cd = cd / 1000 * rng.uniform(0.85, 1.15)
            t0 = on[i]; nxt = on[i + 1] if i + 1 < len(N) else None; tied = i + 1 < len(N) and N[i + 1][0] == t + l
            end = t0 + l * sp * (1.0 if tied else 0.9)
            if nxt is not None:
                ncd = SYL[style][(i + 1) % len(syl)][1] / 1000
                end = min(end, nxt - ncd - legato_gap)
            end = max(end, t0 + 0.05)
            sil(t0 - cd - cur)
            f = hz(mi) * 2 ** (det / 1200)
            lines.append(f'{c} {cd*1000:.1f}' + ('' if c == 't' else f' 50 {f:.1f}')); cur += cd; ccur += cd
            vowel(v, end - t0, pitch_pts(hz(mi), end - t0, scoop, vib, det))
    lines.append('_ 300')
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.pho', 'w').write('\n'.join(lines) + '\n')
        r = subprocess.run(['mbrola', '-e', f'/usr/share/mbrola/{voice}/{voice}', d + '/a.pho', d + '/a.wav'], capture_output=True, text=True)
        if 'unknown' in r.stderr: raise SystemExit(r.stderr[:300])
        w = wave.open(d + '/a.wav'); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    sr = 16000; out = []; pos = 0; debt = 0.0
    for (c0, dur, dc, f) in V:
        if dur - dc < 0.012: continue
        cut = int((c0 + dc / 2) * sr); T0 = int(round(sr / f(dc / 2)))
        if cut - 2 * T0 < pos or cut + 2 * T0 >= len(x): continue
        c = cut - T0 // 2 + int(np.argmax(np.abs(x[cut - T0 // 2: cut + T0 // 2])))  # perde işareti
        g = x[c - T0: c + T0] * np.hanning(2 * T0)
        want = dur - dc + debt; y = np.zeros(int(want * sr) + 4 * T0 + 8); tpos = 0.0; amp = 1.0; centers = []
        while True:
            fr = float(f(dc / 2 + tpos / sr)); T = sr / fr
            if tpos + T / 2 > want * sr and centers: break
            k = int(round(tpos)); amp = min(1.06, max(0.94, amp + rng.normal(0, 0.006))); y[k: k + 2 * T0] += g * amp * (T / T0) ** 0.5; centers.append(k); tpos += T * (1 + rng.normal(0, 0.002))
        L = centers[-1]; debt = want - L / sr
        # y[T0] = x[c]: ilk tanenin sol yarısı x[c-T0:c] ile, son tanenin (merkezi c+L) sağ yarısı x[c:c+T0] ile çapraz geçer; eklenen süre tam L
        left = x[pos: c].copy(); left[-T0:] *= np.hanning(2 * T0)[T0:]
        seg = y[: L + 2 * T0].copy(); seg[:T0] += left[-T0:]; seg[L + T0:] += x[c: c + T0] * np.hanning(2 * T0)[:T0]
        out.append(left[:-T0]); out.append(seg); pos = c + T0
    out.append(x[pos:]); x = np.concatenate(out)
    if style == 'mm':
        x = sosfilt(butter(4, 520 / 8000, 'low', output='sos'), x) * 1.6
    return resample_poly(x, 3, 1).astype(np.float32)

def click(acc):
    """uygulamanın kayıt tıkı: kısa, tiz (sesin perde bandının üstünde)"""
    n = int(SR * 0.018); t = np.arange(n) / SR; f = 6800 if acc else 5600
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.004) * np.minimum(1, t / 0.0004)).astype(np.float32)

def pink(n):
    w = rng.normal(0, 1, n).astype(np.float32); sos = butter(1, 400 / (SR / 2), 'low', output='sos'); return sosfilt(sos, w) * 3 + w * 0.3

def take(name, m, bpm, style, voice, cond, lat=0.0, jit=0.015, bias=0.0, drift=0.0, det=0.0, snr=32, bleed=None, lead_bars=1, scoop=1.0, vib=18, tr=0, gap=0.0):
    """cond bilgi amaçlı. lat: çıkış+giriş gecikmesi (sn). bleed: tık sesinin kayda sızma düzeyi (sese göre dB) ya da None (kulaklık).
    drift: ölçü başına tempo kayması oranı (tıksız söyleme)."""
    sp = 60 / bpm / Q; B = m['num'] * Q * 4 // m['den']; lead = lead_bars * B * sp + 0.25  # kayıt başı -> ilk ölçü başı (bağlam saati)
    N = [(t, l, mi + tr) for t, l, mi in m['notes']]; mm = dict(m, notes=N)
    rate = [drift * 0.6 + rng.normal(0, abs(drift) * 0.5) if drift else 0.0 for _ in range(m['bars'] + 1)]; cum = np.concatenate([[0], np.cumsum([B * sp * (1 + r) for r in rate])])
    on = [float(cum[t // B] + (t % B) * sp * (1 + rate[t // B]) + rng.normal(0, jit) + bias) for (t, l, mi) in N]
    base = 0.2 - min(0, min(on))  # ses dosyasının başındaki pay
    v = render(mm, bpm, style, voice, [o + base for o in on], scoop=scoop, vib=vib, det=det, legato_gap=gap)
    total = int((lead + m['bars'] * B * sp + 1.2) * SR); x = np.zeros(total, np.float32)
    s0 = int((lead + lat - base) * SR); a = max(0, s0); e = min(total, s0 + len(v)); x[a:e] += v[a - s0:e - s0]
    vr = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) if np.any(np.abs(v) > 0.02) else 0.1; x *= 0.12 / vr
    # tıklar: sayım ölçüsü + (bleed verilmişse) kayıt boyunca; bağlam saatinde bilinen zamanlar
    beat = Q * 4 // m['den'] * sp; ct = []; k = 0
    while 0.25 + k * beat < lead + m['bars'] * B * sp - 0.01: ct.append((0.25 + k * beat, k % m['num'] == 0)); k += 1
    if bleed is not None:
        ir = np.zeros(int(SR * 0.03), np.float32); ir[0] = 1; ir[1:] += rng.normal(0, 1, len(ir) - 1).astype(np.float32) * np.exp(-np.arange(1, len(ir)) / (SR * 0.006)) * 0.25
        g = 0.12 * 1.4 * 10 ** (bleed / 20)
        for (t, acc) in ct:
            c = np.convolve(click(acc), ir)[:int(SR * 0.05)] * g * (1.0 if acc else 0.8); i = int((t + lat) * SR)
            if i + len(c) < total: x[i:i + len(c)] += c
    x += pink(total) * 0.12 * 10 ** (-snr / 20) / 1.2
    x = np.clip(x, -1, 1)
    os.makedirs(OUT, exist_ok=True)
    w = wave.open(f'{OUT}/{name}.wav', 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(dict(name=name, mel=m['name'], grid=m['grid'], bars=m['bars'], num=m['num'], den=m['den'], bpm=bpm, style=style, voice=voice, cond=cond, lat=lat, bleed=bleed, drift=drift, gap=gap, jit=jit,
                   lead=lead, clicks=[[round(t, 5), int(a)] for t, a in ct], det=det, notes=N, on=[round(lead + lat + o, 4) for o in on]), open(f'{OUT}/{name}.json', 'w'))

if __name__ == '__main__':
    import shutil; shutil.rmtree(OUT, ignore_errors=True)
    styles = ['na', 'da', 'la', 'du', 'ta', 'daba', 'nani', 'mm', 'aa']; n = 0
    for mi, m in enumerate(MEL):
        for si, st in enumerate(styles):
            if st == 'aa' and m['name'] in ('tekrar', 'tekrar16', 'sus', 'uzun', 'sicrama'): continue  # tek nefeste aynı sesi tekrar etmek / sıçramak olmaz
            for ci, cond in enumerate(['hoparlor', 'kulaklik', 'eski']):
                if (mi + si + ci) % 3 and cond != 'hoparlor': continue
                bpm = [66, 84, 100, 120][(mi + si + ci) % 4]
                if m['grid'] == 3 and bpm > 100: bpm = 92
                voice = ['us2', 'us1'][(mi + si) % 2]; tr = (-7 if voice == 'us2' else 3) + [0, 2, -2][(mi + ci) % 3]
                det = float(rng.uniform(-45, 45)); jit = float(rng.uniform(0.010, 0.022)); bias = float(rng.uniform(-0.02, 0.025))
                kw = dict(det=det, jit=jit, bias=bias, tr=tr, snr=float(rng.uniform(24, 38)), scoop=float(rng.uniform(0.3, 1.6)), vib=float(rng.uniform(5, 30)), gap=float(rng.choice([0.0, 0.0, rng.uniform(0.008, 0.04)])))
                if cond == 'hoparlor': kw.update(lat=float(rng.uniform(0.06, 0.26)), bleed=float(rng.uniform(-22, 2)))
                if cond == 'kulaklik': kw.update(lat=float(rng.uniform(0.03, 0.28)), bleed=None)
                if cond == 'eski': kw.update(lat=float(rng.uniform(0.04, 0.22)), bleed=None, drift=float(rng.uniform(0.004, 0.014)) * rng.choice([-1, 1]))
                take(f"{m['name']}_{st}_{cond}_{bpm}", m, bpm, st, voice, cond, **kw); n += 1
    print(n, 'kayıt')
