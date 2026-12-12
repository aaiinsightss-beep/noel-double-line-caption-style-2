"""Study a reference reel the way this style was extracted (references/DNA.md). Writes JPG sheets next to OUT; LOOK at them.
usage:
  python ref_study.py sheet  <video> <out.jpg>                    full frames every 2 s (layout, b-roll vs A-roll, positions)
  python ref_study.py band   <video> <out.jpg> [y0 y1]            caption band (default y 1060-1390) every 0.5 s with a 54 px grid
  python ref_study.py dense  <video> <out.jpg> <t0> <dur> [y0 y1] every frame of a window (entrances, fades, state switches)
  python ref_study.py cuts   <video> <out_prefix>                 every cut + 4 frames before / 5 after (transitions)
  python ref_study.py lines  <video> <t1,t2,...>                  near-white text rows at those times: cap top/bottom/height, x span
  python ref_study.py timing <video> <words.json>                 caption state changes vs word onsets (median = lead/lag)
  python ref_study.py fonts  "<TEXT>" <cap_px> <width_px> <stem_px> match Montserrat weight + tracking to a measured line
"""
import sys, os, json, glob, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cmd = sys.argv[1]

def frames_at(path, times, crop=None, size=None):
    c = cv2.VideoCapture(path); out = []
    for t in times:
        c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, x = c.read()
        if not ok: continue
        if crop: x = x[crop[0]:crop[1]]
        im = Image.fromarray(cv2.cvtColor(x, cv2.COLOR_BGR2RGB))
        if size: im = im.resize((size, int(im.height * size / im.width)))
        ImageDraw.Draw(im).text((4, 4), f'{t:.2f}', fill='yellow'); out.append(im)
    return out

def tile(ims, cols, out):
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h))
    for i, im in enumerate(ims): S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out, quality=88); print(out, len(ims), 'tiles')

def dur(path):
    c = cv2.VideoCapture(path); return c.get(7) / c.get(5), c.get(5)

if cmd == 'sheet':
    d, _ = dur(sys.argv[2]); tile(frames_at(sys.argv[2], np.arange(0, d, 2.0), size=270), 8, sys.argv[3])
elif cmd == 'band':
    y0, y1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1060, 1390)
    d, _ = dur(sys.argv[2]); ims = frames_at(sys.argv[2], np.arange(0, d, 0.5), (y0, y1), 540)
    for im in ims:
        dr = ImageDraw.Draw(im)
        for x in range(0, 540, 27): dr.line([(x, 0), (x, im.height)], fill=(255, 0, 0, 60))
    tile(ims, 5, sys.argv[3])
elif cmd == 'dense':
    t0, dd = float(sys.argv[4]), float(sys.argv[5]); y0, y1 = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (1000, 1420)
    _, fps = dur(sys.argv[2]); tile(frames_at(sys.argv[2], np.arange(t0, t0 + dd, 1 / fps), (y0, y1), 360), 6, sys.argv[3])
elif cmd == 'cuts':
    c = cv2.VideoCapture(sys.argv[2]); fps = c.get(5); F = []
    while True:
        ok, x = c.read()
        if not ok: break
        F.append(cv2.resize(x, (135, 240)))
    H = [cv2.normalize(cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1], None, [16, 8], [0, 180, 0, 256]), None).flatten() for f in F]
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.int16) for f in F]
    cuts = [i for i in range(1, len(F)) if cv2.compareHist(H[i - 1], H[i], cv2.HISTCMP_CORREL) < 0.6 or np.abs(g[i] - g[i - 1]).mean() > 28]
    ev = []
    for i in cuts:
        if ev and i - ev[-1][-1] <= 3: ev[-1].append(i)
        else: ev.append([i])
    print(len(ev), 'cut events at', [round(e[0] / fps, 2) for e in ev])
    for part in range(0, len(ev), 8):
        rows = []
        for e in ev[part:part + 8]:
            for k in range(e[0] - 4, e[0] + 6):
                im = Image.fromarray(cv2.cvtColor(F[max(0, min(len(F) - 1, k))], cv2.COLOR_BGR2RGB))
                ImageDraw.Draw(im).text((2, 2), f'{k} {k / fps:.2f}', fill='yellow'); rows.append(im)
        tile(rows, 10, f'{sys.argv[3]}_{part // 8}.jpg')
elif cmd == 'lines':
    c = cv2.VideoCapture(sys.argv[2])
    for t in map(float, sys.argv[3].split(',')):
        c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, x = c.read()
        w = x.min(2) > 235; rows = w[700:1600].sum(1); ys = [i + 700 for i, v in enumerate(rows) if v > 25]; runs = []
        for y in ys:
            if runs and y - runs[-1][1] <= 3: runs[-1][1] = y
            else: runs.append([y, y])
        out = []
        for a, b in runs:
            if b - a < 15: continue
            cols = np.where(w[a:b + 1].sum(0) > 2)[0]
            out.append(f'cap {a}-{b} ({b - a + 1} px) x {cols.min()}-{cols.max()} ({cols.max() - cols.min()} px)')
        print(f'{t:.2f}s', ' | '.join(out) or 'no text')
elif cmd == 'timing':
    W = json.load(open(sys.argv[3])); on = np.array([w['s'] for w in W])
    c = cv2.VideoCapture(sys.argv[2]); fps = c.get(5); prev, i, ev = None, 0, []
    while True:
        ok, x = c.read()
        if not ok: break
        m = cv2.cvtColor(x[1080:1360], cv2.COLOR_BGR2GRAY) > 246
        if prev is not None and (m ^ prev).sum() > 4000 and m.sum() > 3000: ev.append(i / fps)
        prev, i = m, i + 1
    d, last = [], -1
    for t in ev:
        if t - last < 0.13: continue
        last = t; k = np.argmin(abs(on - t)); d.append(t - on[k]); print(f'{t:.3f}  {W[k]["w"]:<14} {on[k]:.3f}  {t - on[k]:+.3f}')
    print('median caption-vs-word', round(float(np.median(d)), 3), 's over', len(d), 'changes')
elif cmd == 'fonts':
    text, cap, wid, stem = sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    fdirs = [os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Windows\Fonts'), r'C:\Windows\Fonts', os.path.join(os.path.dirname(__file__), '..', 'assets', 'fonts')]
    for wt in ('Thin', 'ExtraLight', 'Light', 'Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold', 'Black'):
        path = next((os.path.join(d, f'Montserrat-{wt}.ttf') for d in fdirs if os.path.exists(os.path.join(d, f'Montserrat-{wt}.ttf'))), None)
        if not path: continue
        f = ImageFont.truetype(path, 200); im = Image.new('L', (3000, 400)); ImageDraw.Draw(im).text((20, 50), text, font=f, fill=255)
        a = np.asarray(im); ys = np.where(a.max(1) > 128)[0]; xs = np.where(a.max(0) > 128)[0]
        size = 200 * cap / (ys[-1] - ys[0] + 1); nat = (xs[-1] - xs[0] + 1) * size / 200
        row = a[int(ys[0] + 0.3 * (ys[-1] - ys[0]))]; runs, x = [], 0   # 30 % down: below T/E top bars, above H/E middle bars
        while x < len(row):
            if row[x] > 240:
                s0 = x
                while x < len(row) and row[x] > 240: x += 1
                runs.append(x - s0)
            x += 1
        st = float(np.median(sorted(runs)[:3])) * size / 200 if runs else 0
        print(f'{wt:<10} size {size:6.1f}px  stem {st:5.1f} (ref {stem})  tracking {(wid - nat) / max(1, len(text) - 1) / size:+.3f}em')
