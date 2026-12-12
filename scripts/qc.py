"""QC a CAPTIONS-ONLY render (build with QC=1) against the base export, frame by frame.
usage: python qc.py <project_dir> <render.mp4> [sheet.jpg]
1. timing: text visible exactly on each piece's frames (diff render vs base); line 2 not before its frame.
2. sync: every word's line is fully on by the word's onset + 1 f, and still on at its end.
3. sheet: one still per caption state (full opacity) for the visual / typo / face / shadow check - LOOK at it.
Known harmless flags (the reference does the same): 'text missing' on a state switch frame (thin line at 35 %), and
'line 2 early' right under a giant state-1 line (its shadow reaches the line-2 band)."""
import cv2, json, sys, os, numpy as np
from PIL import Image, ImageDraw
P = os.path.abspath(sys.argv[1]); R = sys.argv[2]; SHEET = sys.argv[3] if len(sys.argv) > 3 else None
Q = json.load(open(os.path.join(P, 'qc.json'), encoding='utf-8'))
FPS, PCS, G = Q['fps'], Q['pieces'], Q['groups']
r, b = cv2.VideoCapture(R), cv2.VideoCapture(os.path.join(P, Q['video']))
assert int(r.get(7)) == int(b.get(7)), f'frame count differs {int(r.get(7))} vs {int(b.get(7))}'

def line2_band(p):
    k = Q['scale_broll'] if p['mode'] == 'b' else 1
    t2 = p['y1'] + Q['cap_l'] * p['s1t'] / 2 + Q['gap'] * k
    return t2 + 4, t2 + 0.7 * p['s2'] - 4

on_any, on2, stills, want = [], [], {}, {}
for n, p in enumerate(PCS):
    if p['first']: want[p['a'] + 3] = n
    if p['f2'] is not None and p['a'] <= p['f2'] + 3 < p['b']: want[p['f2'] + 3] = n
f = 0
while True:
    ok1, x = r.read(); ok2, y = b.read()
    if not (ok1 and ok2): break
    d = cv2.absdiff(x, y).max(2) > 45
    on_any.append(d[700:1500].sum() > 400)
    p = next((p for p in PCS if p['a'] <= f < p['b']), None)
    if p and p['s2']:
        lo, hi = line2_band(p); top = max(lo, p['y1'] + 0.40 * p['s1b'] + 8)   # below the big state-1 line and its shadow
        on2.append(top < hi - 10 and d[int(top):int(hi)].sum() > 400)
    else: on2.append(False)
    if f in want: stills[f] = x.copy()
    f += 1

bad, exp = [], np.zeros(f, bool)
for p in PCS: exp[p['a']:p['b']] = True
for i in range(f):
    if exp[i] != on_any[i]:
        if exp[i] and any(p['a'] == i and p['first'] for p in PCS): continue     # 35 % first frame may read faint
        bad.append((round(i / FPS, 3), 'text missing' if exp[i] else 'text where none should be'))
for p in PCS:
    if p['f2'] is None: continue
    for i in range(p['a'], min(p['f2'], p['b'])):
        if on2[i]: bad.append((round(i / FPS, 3), f'line 2 "{p["l2"]}" early (due {p["f2"] / FPS:.3f})')); break
    if p['f2'] + 2 < p['b'] and not on2[p['f2'] + 2]: bad.append((round(p['f2'] / FPS, 3), f'line 2 "{p["l2"]}" missing'))

late, cut = [], []
for n, g in enumerate(G):
    full1 = g['f0'] if g['late'] else g['f0'] + 2
    for w, s, e in g['l1']:
        if full1 > round(s * FPS) + 1: late.append((w, round(s, 2), f'line full {(full1 - s * FPS):.1f} f after word'))
    if g['l2']:
        if g['f2'] is None: late.append((g['l2'][0][0], 'line 2 never shown'))
        else:
            for w, s, e in g['l2']:
                if g['f2'] + 3 > round(s * FPS) + 1: late.append((w, round(s, 2), f'line 2 full {(g["f2"] + 3 - s * FPS):.1f} f after word'))
    last = (g['l2'] or g['l1'])[-1]
    nxt = G[n + 1]['f0'] if n + 1 < len(G) else 10 ** 9
    if g['f1'] < round(last[2] * FPS) - 2 and nxt - g['f1'] > 1: cut.append((last[0], round(last[2], 2), 'caption gone before word ends'))
early = [(g['l1'][0][0], round(g['l1'][0][1] - g['f0'] / FPS, 2)) for g in G if g['l1'][0][1] - g['f0'] / FPS > 0.30]
print('frames', f, '| timing problems:', bad or 'none')
print('late words:', late or 'none'); print('cut-off words:', cut or 'none'); print('captions up >0.3 s before first word:', early or 'none')

if SHEET:
    ks = sorted(stills); tw, th, cols = 270, 480, 8
    rows = (len(ks) + cols - 1) // cols
    S = Image.new('RGB', (cols * tw, rows * (th + 16)), 'white'); D = ImageDraw.Draw(S)
    for i, k in enumerate(ks):
        im = Image.fromarray(cv2.cvtColor(stills[k], cv2.COLOR_BGR2RGB)).resize((tw, th))
        S.paste(im, ((i % cols) * tw, (i // cols) * (th + 16) + 16)); D.text(((i % cols) * tw + 3, (i // cols) * (th + 16) + 2), f'{k / FPS:.2f}s', fill='black')
    S.save(SHEET, quality=88); print('sheet', SHEET, len(ks), 'stills')
