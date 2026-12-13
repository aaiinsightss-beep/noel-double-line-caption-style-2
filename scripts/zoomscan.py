"""Per-frame zoom of a render vs the export (camera origin 540,720): catches 1-frame zoom flashes and any zoom on b-roll.
usage: python zoomscan.py <project_dir> <render.mp4>        exit 1 on a problem
A flash = the scale jumps for one frame and comes back (Post 7 v2: a tween starting on the cut frame was missed by the seek).
Scale steps are listed too: they must only happen on cuts. Frames under a light leak can't be measured (error > 5): skipped."""
import cv2, numpy as np, sys, os, json
P, R = os.path.abspath(sys.argv[1]), sys.argv[2]
C = json.load(open(os.path.join(P, 'project.json'), encoding='utf-8'))
num, den = (C.get('fps', '24000/1001') + '/1').split('/')[:2]; FPS = float(num) / float(den)
BR = [(round(a * FPS), round(b * FPS)) for a, b in C['broll_clips']]
cr, cb = cv2.VideoCapture(R), cv2.VideoCapture(os.path.join(P, C['video']))
S = np.round(np.arange(1.0, 1.201, 0.005), 3); v = []; f = 0
while True:
    a, r = cr.read(); b, e = cb.read()
    if not (a and b): break
    r = cv2.cvtColor(cv2.resize(r, (270, 480)), cv2.COLOR_BGR2GRAY)[20:220].astype(np.float32)   # top of frame: above captions + shade
    e = cv2.cvtColor(e, cv2.COLOR_BGR2GRAY); err = []
    for s in S:
        M = np.float32([[s, 0, 540 * (1 - s)], [0, s, 720 * (1 - s)]])
        err.append(np.abs(cv2.resize(cv2.warpAffine(e, M, (1080, 1920)), (270, 480))[20:220].astype(np.float32) - r).mean())
    v.append((f, float(S[int(np.argmin(err))]), float(min(err)))); f += 1
ok = lambda *x: all(q[2] < 5 for q in x)
flash = [c[0] for p, c, n in zip(v, v[1:], v[2:]) if ok(p, c, n) and abs(c[1] - p[1]) > .012 and abs(n[1] - c[1]) > .012 and (c[1] - p[1]) * (n[1] - c[1]) < 0]
broll = [(f, s) for f, s, e in v if e < 5 and s > 1.004 and any(a <= f < b for a, b in BR)]
print(f'{len(v)} frames | 1-frame flashes: {flash or "none"} | b-roll frames zoomed: {broll[:8] or "none"} | max scale {max(s for f, s, e in v if e < 5)}')
sys.exit(1 if flash or broll else 0)
