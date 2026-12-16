"""Pose of every frame of the Moeller video (moeller3.py) as JSON for r3d.html: one list per scene."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # moeller3.py, rig3.py, core.py
import moeller3 as M
R, B = M.R, M.R.BODY
J = lambda q: [round(c, 4) for c in q]
arm = lambda A: {k: J(A[k]) for k in ('S', 'E', 'W', 'G', 'tip', 'butt')}
base = {'hip': J(B.hip), 'shoulders': J((0, R.SHY, B.zs)), 'seat': B.seat_y, 'hh': False, 'curlSign': 1,
        'L': arm(M.LEFT), 'legs': {str(s): {'knee': J(B.knee[s]), 'ankle': J(B.ankle[s]), 'toe': J(B.toe[s])} for s in (1, -1)}}
views = {}
for k, (VF, VS) in M.VIEWS.items():
    views[k] = {'F': VF.F, 'fox': VF.ox, 'foy': VF.oy, 'zc': VF.zc, 'yc': VF.yc, 'pitch': VF.pitch, 'K': VS.K, 'sox': VS.ox, 'soy': VS.oy}
out = {'base': base, 'views': views, 'cfg': {'x0': 24, 'w': M.WPX - 48, 'fy0': M.FY0, 'hf': M.FY1 - M.FY0, 'sy0': M.SY0, 'hs': M.SY1 - M.SY0,
       'bg': '#1b1b1d'}, 'scenes': {}}
for n in M.ORDER:
    sc = M.SCENES[n]
    out['scenes'][n] = {'view': sc.view, 'R': [arm(M.pose(sc.K, sc.ufun(i / M.FPS))) for i in range(round(sc.T * M.FPS))]}
json.dump(out, open(sys.argv[1], 'w'))
print({n: len(s['R']) for n, s in out['scenes'].items()})
