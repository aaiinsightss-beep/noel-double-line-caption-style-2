"""Noel Double Line Caption-Style 2: build the HyperFrames project from project.json + cut/words_fa.json + groups.txt.
usage: python build.py <project_dir>            (env QC=1: captions only - no zooms, shade, leaks or card - for qc.py)
Writes <project_dir>/hf/index.html, hf/compositions/captions.html, pieces.json, qc.json and zooms.json.

The look (approved: 5280 Post 7 v5, 2026-12-13; measurements in references/DNA.md):
  Montserrat caps, white.  State 1 = the phrase alone in ExtraBold, 755 px wide, max 150 px.  State 2 = when the next
  phrase is spoken, line 1 turns Light (100 px, or 755 px wide if longer) on the same centre and line 2 lands ExtraBold
  (same fit, max 150 px) 28 px under line 1's baseline.  3-frame fades (35/70/100 %), line 2 one frame behind.
  Same size and place on every shot (line-1 cap middle y 1151), A-roll and b-roll.
The rules it enforces (each one cost a review round - references/LESSONS.md):
  forced-aligned words only; nothing on screen before its word; a new caption block on every cut; a caption runs up to
  the cut; zoom in/out on A-roll lines only, back to 1.0 before every cut, nothing on b-roll; leaks only on cuts that
  touch the A-roll, fully covering frame on the cut."""
import json, re, os, sys, shutil
from PIL import ImageFont

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # the skill folder
P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
C = json.load(open(os.path.join(P, 'project.json'), encoding='utf-8'))
QC = os.environ.get('QC', '0') == '1'
num, den = (C.get('fps', '24000/1001') + '/1').split('/')[:2]
FPS = float(num) / float(den)
DUR = float(C['duration'])
NF = int(C.get('frames') or round(DUR * FPS))
HF = os.path.join(P, 'hf')
os.makedirs(os.path.join(HF, 'compositions'), exist_ok=True)
os.makedirs(os.path.join(HF, 'assets', 'fonts'), exist_ok=True)
for f in ('Montserrat-Light.ttf', 'Montserrat-ExtraBold.ttf'):
    if not os.path.exists(os.path.join(HF, 'assets', 'fonts', f)):
        shutil.copy(os.path.join(SK, 'assets', 'fonts', f), os.path.join(HF, 'assets', 'fonts', f))

# enabled b-roll shots (Premiere V3/V5; check clip.disabled - premiere_info.jsx prints it) and A-roll clip edges on V1
BSHOTS = [tuple(c) for c in C['broll_clips']]
CUTS = sorted({round(t, 3) for iv in BSHOTS for t in iv} | set(C.get('aroll_cuts', [])))
LEAD, LEAD2 = 1, 2  # frames: line 1 is 35 % at word-1, 70 % on the word, 100 % at +1; line 2 the same (it lags 1 f). Never earlier.
SNAP_BEFORE, SNAP_AFTER = 7, 2   # a caption start this close to a cut moves onto the cut (a block never shows > 2 f before its word)
HOLD = 0.45         # s a caption stays after its last word when the speaker pauses

# --- style (measured on the references at 1080x1920) ---
F_DIR = os.path.join(HF, 'assets', 'fonts')
TR_B, TR_L = -0.03, -0.05        # tracking (em) ExtraBold / Light
THIN = 100                       # Light line size (cap 70 px)
FIT = 755                        # line width target (THE CHEAPEST, BECAUSE, DIFFERENT ... all 755 px)
MINB, MAXW = 82, 980             # bold size floor, absolute max width
MAXB1, MAXB2 = 150, 150          # size ceiling: no phrase bigger than the reference's BECAUSE (bigger looked 'humongous')
GAP = 28                         # line-1 baseline -> line-2 cap top (px)
Y1 = C.get('y_aroll', 1151)      # line-1 cap middle on EVERY shot (chest, under the shirt logo); b-roll the same
BRIGHT = 125                     # luma behind the text above which the glyph shadow is firmer
CAP_L, CAP_B = 0.70, 0.70        # cap height / size (Light, ExtraBold)

def fi(t): return int(round(t * FPS))
def norm(s): return re.sub(r"[^a-z0-9]", '', s.lower())

_fonts = {}
def width(text, weight, size):
    f = _fonts.setdefault(weight, ImageFont.truetype(os.path.join(F_DIR, f'Montserrat-{weight}.ttf'), 200))
    l, t, r, b = f.getbbox(text)
    tr = TR_B if weight == 'ExtraBold' else TR_L
    return (r - l) / 200 * size + tr * size * (len(text) - 1)

def bold_size(text, mx):
    s = FIT / width(text, 'ExtraBold', 1)
    if s < MINB: s = min(MINB, MAXW / width(text, 'ExtraBold', 1))
    return round(min(s, mx), 1)

def thin_size(text):
    # reference: Light 100 px, but a long line shrinks to the same 755 px width ("CONTRACTOR STARTS", "AND END UP WITH")
    return round(min(THIN, FIT / width(text, 'Light', 1)), 1)

# --- transcript + fixes for what whisper misheard ({"from": [spoken tokens], "to": [caption words]}) ---
WORDS = os.path.join(P, 'cut', 'words_fa.json')     # forced-aligned only: whisper onsets run 0.2-0.6 s early (Post 7 MUST FIX)
if not os.path.exists(WORDS): sys.exit('cut/words_fa.json missing: run scripts/align.py base.mp4 cut/words.json cut/words_fa.json')
W = json.load(open(WORDS, encoding='utf-8'))
W = [(w['w'].strip(), w['s'], w['e']) for w in W]
for fx in C.get('fixes', []):
    src, dst, i = [norm(x) for x in fx['from']], fx['to'], 0
    while i <= len(W) - len(src):
        if [norm(w[0]) for w in W[i:i + len(src)]] == src:
            span, n, m = W[i:i + len(src)], len(src), len(dst)
            cut = [int(j * n / m + 0.5) for j in range(m + 1)]          # spread the spoken span over the caption words
            W[i:i + n] = [(dst[j], span[cut[j]][1], span[max(cut[j], cut[j + 1] - 1)][2]) for j in range(m)]
            i += m
        else: i += 1
toks, i = [], 0
while i < len(W):
    if i + 1 < len(W) and W[i + 1][0].startswith('-'):     # "half -finished" -> "half-finished"
        toks.append((W[i][0] + W[i + 1][0], W[i][1], W[i + 1][2])); i += 2
    else: toks.append(W[i]); i += 1

groups, k = [], 0
for line in open(os.path.join(P, 'groups.txt'), encoding='utf-8'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    g = {'l1': [], 'l2': []}
    for key, txt in zip(('l1', 'l2'), [p.strip() for p in line.split('|')]):
        for word in txt.split():
            if word.startswith('-') and len(word) > 1:      # spoken but dropped from the caption ("-um")
                assert norm(toks[k][0]) == norm(word[1:]), (word, toks[k]); k += 1; continue
            t = toks[k]
            assert norm(t[0]) == norm(word), f'mismatch: caption "{word}" vs spoken "{t[0]}" at {t[1]:.2f}'
            g[key].append((word, t[1], t[2])); k += 1
    groups.append(g)
assert k == len(toks), f'{len(toks) - k} spoken words not captioned: {toks[k:k+5]}'

def clean(s): return re.sub(r"[.,!?;:]", '', s).upper()   # no punctuation on screen (editor's note); apostrophes and hyphens stay

def is_b(t): return any(a <= t < b for a, b in BSHOTS)

def snap(f):
    """a caption start up to 7 f before / 2 f after a cut moves onto it (a block starts with its shot)"""
    for c in CUTS:
        cf = fi(c)
        if cf - SNAP_BEFORE <= f <= cf + SNAP_AFTER: return cf
    return f

for n, g in enumerate(groups):
    raw = max(0, fi(g['l1'][0][1]) - LEAD)
    g['f0'] = snap(raw); g['late'] = g['f0'] > raw
    g['f2'] = max(g['f0'] + 2, fi(g['l2'][0][1]) - LEAD2) if g['l2'] else None
for n, g in enumerate(groups):
    nxt = groups[n + 1]['f0'] if n + 1 < len(groups) else NF
    last = (g['l2'] or g['l1'])[-1][2]
    cutf = {fi(x) for x in CUTS}
    gap = 0 if nxt in cutf else 1          # next caption starts on a cut: run up to it (editor: a 1-frame blank before a cut looks abrupt)
    end = min(nxt - gap, fi(last + HOLD))
    after = [cf for cf in sorted(cutf) if cf > fi(last)]
    if after: end = min(end, after[0])   # a new shot starts a new caption block: never hold past a cut
    c = [fi(x) for x in CUTS if end - 1 <= fi(x) <= end + 7 and fi(x) <= nxt - gap]
    g['f1'] = c[0] if c else end
    if g['f2'] is not None and g['f2'] >= g['f1'] - 2: g['f2'] = None   # no room: never show line 2 for <2 f

# every cut starts a new caption block (editor, Post 7): no group may hold words on both sides of a cut
_cross = []
for g in groups:
    ws = g['l1'] + g['l2']
    for cf in sorted({fi(x) for x in CUTS}):
        if g['f0'] + 2 < cf <= fi(ws[-1][1]) and any(fi(w[1]) < cf for w in ws):
            _cross.append(f"{cf / FPS:.3f}s  {clean(' '.join(w for w, *_ in g['l1']))} | {clean(' '.join(w for w, *_ in g['l2']))}"); break
if _cross: sys.exit('groups.txt: these blocks run over a cut - split them so the words after the cut start a new block:\n  ' + '\n  '.join(_cross))

# pieces: split where A-roll / b-roll changes (only the shadow strength differs), no re-fade at the split
pieces = []
for n, g in enumerate(groups):
    bounds = [g['f0']] + [fi(c) for c in CUTS if g['f0'] < fi(c) < g['f1'] and is_b((fi(c) - 0.5) / FPS) != is_b((fi(c) + 0.5) / FPS)] + [g['f1']]
    for j, (a, b) in enumerate(zip(bounds, bounds[1:])):
        if b - a < 1: continue
        pieces.append({'g': n, 'a': a, 'b': b, 'first': j == 0, 'late': g['late'], 'mode': 'b' if is_b((a + 0.5) / FPS) else 'a',
                       'l1': clean(' '.join(w for w, *_ in g['l1'])), 'l2': clean(' '.join(w for w, *_ in g['l2'])),
                       'f2': g['f2']})

# bright b-roll behind the text gets a firmer glyph shadow (no box, no dimming - reference treatment)
import cv2
_cap = cv2.VideoCapture(os.path.join(P, C['video']))
for p in pieces:
    p['bright'] = False
    if p['mode'] != 'b': continue
    vals = []
    for fr_ in (0.2, 0.5, 0.8):
        _cap.set(cv2.CAP_PROP_POS_FRAMES, int(p['a'] + fr_ * (p['b'] - p['a'])))
        ok, im = _cap.read()
        if ok: vals.append(cv2.cvtColor(im[1080:1370, 150:930], cv2.COLOR_BGR2GRAY).mean())   # the band behind the text
    p['luma'] = round(float(max(vals)), 1); p['bright'] = bool(p['luma'] > BRIGHT)

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')

rows, fades = [], []
for n, p in enumerate(pieces):
    s1b, s1t = bold_size(p['l1'], MAXB1), thin_size(p['l1'])
    s2 = bold_size(p['l2'], MAXB2) if p['l2'] else 0
    gap, y1 = GAP, Y1
    # line-height 1 box: baseline at 0.8585 em (asc 968 + desc 251 = 1.219 em, half-leading -0.1095), cap 0.70 em
    CM = 0.8585 - 0.35
    html = (f'      <div class="ln b st1" style="top:{y1 - CM * s1b:.1f}px;font-size:{s1b}px">{esc(p["l1"])}</div>\n')
    st2 = ''
    if p['l2'] and p['f2'] is not None:
        top2 = y1 + CAP_L * s1t / 2 + gap - (0.8585 - 0.70) * s2
        st2 = (f'      <div class="ln t st2" style="top:{y1 - CM * s1t:.1f}px;font-size:{s1t}px">{esc(p["l1"])}</div>\n'
               f'      <div class="ln b st2b" style="top:{top2:.1f}px;font-size:{s2}px">{esc(p["l2"])}</div>\n')
    rows.append(f'    <div id="c{n}" class="clip cap{" bright" if p["bright"] else ""}" data-start="{p["a"] / FPS:.5f}" data-duration="{(p["b"] - p["a"]) / FPS:.5f}" '
                f'data-track-index="0">\n{html}{st2}    </div>')
    # fades (exact frames, stepped like the reference): 35 / 70 / 100 %.  Sets land 0.02 f early: a seek to f/FPS must include them
    a, b, f2 = p['a'], p['b'], p['f2']
    two = st2 != '' and f2 is not None
    in_state2 = two and f2 <= a                       # piece starts after line 2 already landed
    def ramp(sel, f, delay=0):
        for kf, op in ((0, .35), (1, .7), (2, 1)):
            fades.append(f'tl.set("#c{n} {sel}", {{opacity: {op}}}, {(f + delay + kf - 0.02) / FPS:.5f});')
        fades.append(f'tl.set("#c{n} {sel}", {{opacity: 0}}, {max(0, f + delay - 1.02) / FPS:.5f});') if f + delay > a else None
    if in_state2:
        fades.append(f'tl.set("#c{n} .st1", {{opacity: 0}}, {(a - 0.02) / FPS:.5f});')
        fades.append(f'tl.set("#c{n} .st2, #c{n} .st2b", {{opacity: 1}}, {(a - 0.02) / FPS:.5f});')
    else:
        if p['first'] and not p['late']: ramp('.st1', a)
        else: fades.append(f'tl.set("#c{n} .st1", {{opacity: 1}}, {(a - 0.02) / FPS:.5f});')   # continuation, or held to a cut: no fade
        if two and f2 < b:
            fades.append(f'tl.set("#c{n} .st1", {{opacity: 0}}, {(f2 - 0.02) / FPS:.5f});')
            ramp('.st2', f2); ramp('.st2b', f2, 1)
    p.update(s1b=s1b, s1t=s1t, s2=s2, y1=round(y1, 1))
json.dump(pieces, open(os.path.join(P, 'pieces.json'), 'w'), indent=1)
json.dump({'fps': FPS, 'frames': NF, 'video': C['video'], 'gap': GAP, 'cap_l': CAP_L,
           'groups': [{k_: g[k_] for k_ in ('l1', 'l2', 'f0', 'f1', 'f2', 'late')} for g in groups], 'pieces': pieces},
          open(os.path.join(P, 'qc.json'), 'w'), indent=1)

fdir = 'assets/fonts'  # sub-composition is inlined into index.html, so urls resolve from hf/
CAP = f'''<template>
  <style>
    @font-face {{ font-family: 'MontL'; src: url('{fdir}/Montserrat-Light.ttf'); font-weight: 300; }}
    @font-face {{ font-family: 'MontXB'; src: url('{fdir}/Montserrat-ExtraBold.ttf'); font-weight: 800; }}
    #croot {{ position: absolute; inset: 0; }}
    .cap {{ position: absolute; inset: 0; }}
    .ln {{ position: absolute; left: -200px; right: -200px; text-align: center; color: #fff; line-height: 1; white-space: nowrap; opacity: 0; }}
    .b {{ font-family: 'MontXB'; font-weight: 800; letter-spacing: {TR_B}em; }}
    .t {{ font-family: 'MontL'; font-weight: 300; letter-spacing: {TR_L}em; }}
    /* reference shadow: dark, soft, dropped down and slightly right; a faint tight edge keeps thin strokes readable */
    .ln {{ text-shadow: 0 0 0.03em rgba(0,0,0,.35), 0.02em 0.07em 0.07em rgba(0,0,0,.62), 0.03em 0.12em 0.22em rgba(0,0,0,.38); }}
    .t {{ text-shadow: 0 0 0.035em rgba(0,0,0,.55), 0.02em 0.06em 0.06em rgba(0,0,0,.65), 0.03em 0.12em 0.22em rgba(0,0,0,.4); }}
    .bright .b {{ text-shadow: 0 0 0.04em rgba(0,0,0,.5), 0.02em 0.07em 0.08em rgba(0,0,0,.75), 0.03em 0.13em 0.3em rgba(0,0,0,.5); }}
    .bright .t {{ text-shadow: 0 0 0.05em rgba(0,0,0,.7), 0.02em 0.06em 0.07em rgba(0,0,0,.8), 0.03em 0.13em 0.3em rgba(0,0,0,.55); }}
  </style>
  <div id="croot" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-overlap>
{chr(10).join(rows)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10) + '    '.join(fades)}
    tl.set({{}}, {{}}, {DUR});
    window.__timelines["captions"] = tl;
  </script>
</template>
'''
open(os.path.join(HF, 'compositions', 'captions.html'), 'w', encoding='utf-8').write(CAP)

def ft(t): return f'{max(0, fi(t) - 0.02) / FPS:.5f}'   # camera times on exact frames, 0.02 f early (a tween on the exact cut time was missed by the seek: 1-frame zoom flash)
# --- A-roll zooms (Post 7 v5, approved): visible smooth zoom in on a line, hold, zoom back out to 1.0 BEFORE the next cut.
# NEVER on b-roll, never a scale change on a cut (a tween starting on the cut frame was missed by the seek -> 1-frame flash).
def aroll_runs():
    """A-roll stretches between b-roll shots (jump cuts inside a run are fine: the scale is continuous across them)"""
    runs, t = [], 0.0
    for a, b in sorted(BSHOTS) + [(DUR, DUR)]:
        if a - t > 1e-3: runs.append((t, a))
        t = max(t, b)
    return runs

def auto_zooms():
    starts = sorted(g['f0'] / FPS for g in groups)
    text = {round(g['f0'] / FPS, 3): clean(' '.join(w for w, *_ in g['l1'] + g['l2'])) for g in groups}
    Z = []
    for a, b in aroll_runs():
        last = b >= DUR - 0.05
        subs = [(a, b)]
        if b - a >= 6:                                   # long stretch: two zoom cycles, split on a caption start near the middle
            mid = min((x for x in starts if a + 2 < x < b - 2), key=lambda x: abs(x - (a + b) / 2), default=(a + b) / 2)
            subs = [(a, mid), (mid, b)]
        for k, (a2, b2) in enumerate(subs):
            L = b2 - a2
            if L < 1.6:
                if last and k == len(subs) - 1 and L >= 0.5:   # last shot, no cut after: a gentle push to the end
                    Z.append({'t': round(a2 + 0.05, 3), 'from': 1.0, 'to': 1.08, 'dur': round(L - 0.1, 3), 'ease': 'sine.out', 'why': 'end push'})
                continue
            amp, d = (1.15, 0.8) if L >= 2.5 else (1.12, 0.6)
            tin = next((x for x in starts if a2 + 0.04 <= x <= b2 - 2 * d - 0.3), a2 + 0.1)
            end = b2 - 2 / FPS if not (last and k == len(subs) - 1) else None
            Z.append({'t': round(tin, 3), 'from': 1.0, 'to': amp, 'dur': d, 'ease': 'power2.inOut',
                      'why': text.get(round(tin, 3), '')})
            if end is None: continue                    # last line of the video: stay in
            dout = min(0.85, max(0.5, end - tin - d - 0.3))
            if tin + d > end - dout: d = dout = (end - tin) / 2; Z[-1]['dur'] = round(d, 3)
            Z.append({'t': round(end - dout, 3), 'from': amp, 'to': 1.0, 'dur': round(dout, 3), 'ease': 'power2.inOut'})
    return Z

ZOOMS = C.get('zooms', 'auto')
if ZOOMS == 'auto': ZOOMS = auto_zooms()
ZOOMS = [z for z in ZOOMS if 'set' not in z] + [{'t': a, 'set': 1} for a, b in BSHOTS]   # every b-roll shot starts at 1.0
ZOOMS.sort(key=lambda z: (z['t'], 'set' not in z))
for key in ('push', 'opening', 'whips'):   # old-version moves the editor rejected
    assert not C.get(key), f'project.json "{key}": not part of this style (no b-roll push, no opening zoom, no whip-pans)'
for z in ZOOMS:
    if 'set' in z: continue
    a, b = z['t'], z['t'] + z['dur']
    bad = [s for s in BSHOTS if a < s[1] - 1e-3 and b > s[0] + 1e-3]
    assert not bad, f'zoom {z} runs over b-roll {bad[0]}: zooms are for A-roll lines only'
for a, b in aroll_runs():     # A-roll after b-roll starts at 1.0 (the Post 7 "zoom right after the b-roll" flash)
    inside = [z for z in ZOOMS if 'set' not in z and a - 1e-3 <= z['t'] < b]
    if inside:
        inside.sort(key=lambda z: z['t']); cur, t_end = 1.0, a     # continuous scale: starts at 1.0, each tween picks up where the last ended
        for z in inside:
            assert abs(z['from'] - cur) < 1e-6 and z['t'] >= t_end - 1e-3, f'zoom {z} jumps (scale was {cur}): every zoom starts where the last one ended, from 1.0 after a cut'
            cur, t_end = z['to'], z['t'] + z['dur']
        zl = inside[-1]
        assert b >= DUR - 0.05 or (abs(zl['to'] - 1) < 1e-6 and zl['t'] + zl['dur'] <= b + 1e-3), \
            f'A-roll run {a:.3f}-{b:.3f} must be back at scale 1.0 by its cut (last zoom {zl})'
json.dump([z for z in ZOOMS if 'set' not in z], open(os.path.join(P, 'zooms.json'), 'w'), indent=1)   # what was used (auto or hand)

moves = []
if not QC:
    for z in ZOOMS:
        if 'set' in z: moves.append(f'tl.set("#cam", {{ scale: {z["set"]} }}, {ft(z["t"])});')
        else: moves.append(f'tl.fromTo("#cam", {{ scale: {z["from"]} }}, {{ scale: {z["to"]}, duration: {z["dur"]}, ease: "{z.get("ease", "power2.inOut")}", immediateRender: false }}, {ft(z["t"])});')
# bottom shade (editor's Premiere recipe: Black Video lowered + rectangle mask feathered 1000): a smooth eased black fade
# from the bottom so captions stay clear on A-roll and b-roll; outside #cam (never zoomed), under the captions
SHADE = None if QC else [[740, 0], [880, 0.04], [1030, 0.13], [1180, 0.28], [1320, 0.41], [1480, 0.51], [1680, 0.59], [1920, 0.65]]   # [y_px, alpha], Post 7 v5
shade_tag = ('\n      <div id="shade" style="background: linear-gradient(to bottom, ' +
             ', '.join(f'rgba(0,0,0,{a}) {y / 19.2:.2f}%' for y, a in SHADE) + ')"></div>') if SHADE else ''
# light leaks on topic changes (make_leak.py, screen blend): the fully covering frame (8 of 12) sits ON the cut, clear by +3
LK = {'src': 'leak_a.mp4', 'peak': 8, 'len': 12}
LEAKS = [] if QC else C.get('leaks', [])
for T in C.get('leaks', []):
    assert any(abs(T - c) < 1e-3 for c in CUTS), f'leak {T} is not on a cut'
    assert not (is_b(T - 0.01) and is_b(T + 0.01)), f'leak {T} is between two b-roll shots: b-roll to b-roll cuts stay clean (editor)'
leak_tags = ''.join(f'\n      <video id="leak{i}" class="clip leak" src="assets/{LK["src"]}" data-start="{(fi(T) - LK["peak"]) / FPS:.5f}" data-duration="{LK["len"] / FPS:.5f}" data-track-index="{4 + i}" muted></video>'
                    for i, T in enumerate(LEAKS))
MOVES = '\n      '.join(moves)
CARD = None if QC else C.get('card')      # the Instagram follow card (assets/follow_card), on "follow us"
card_tag = ''
if CARD:
    for src, dst in (('follow.html', os.path.join(HF, 'compositions', 'follow.html')), ('follow_pfp.jpg', os.path.join(HF, 'assets', 'follow_pfp.jpg'))):
        if not os.path.exists(dst): shutil.copy(os.path.join(SK, 'assets', 'follow_card', src), dst)
    card_tag = f'\n      <div id="follow" data-composition-id="follow" class="clip" data-composition-src="compositions/follow.html" data-start="{CARD["at"]}" data-duration="{CARD.get("dur", 3.5):.2f}" data-track-index="2"></div>'
MUSIC = os.path.exists(os.path.join(HF, 'assets', 'music_bed.wav'))
music_tag = (f'\n      <audio id="music" class="clip" src="assets/music_bed.wav" data-start="0" data-duration="{DUR}" data-track-index="3"></audio>'
             if MUSIC else '')

INDEX = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      #cam {{ position: absolute; inset: 0; overflow: hidden; transform-origin: 540px 720px; }}
      #base {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      #shade {{ position: absolute; inset: 0; z-index: 1; pointer-events: none; }}
      #captions {{ position: absolute; inset: 0; z-index: 2; }}
      #follow {{ position: absolute; inset: 0; z-index: 3; }}
      .leak {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; mix-blend-mode: screen; z-index: 4; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920" data-fps="{C.get('fps', '24000/1001')}">
      <div id="cam">
        <video id="base" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true"></video>
      </div>{shade_tag}
      <div id="captions" data-composition-id="captions" class="clip" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="captions"></div>{leak_tags}{card_tag}{music_tag}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {MOVES}
      tl.set({{}}, {{}}, {DUR});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open(os.path.join(HF, 'index.html'), 'w', encoding='utf-8').write(INDEX)
print('QC pass' if QC else 'full', '|', len(groups), 'groups,', len(pieces), 'pieces,', sum(p['mode'] == 'b' for p in pieces), 'on b-roll |',
      len([z for z in ZOOMS if 'set' not in z]), 'zooms,', len(LEAKS), 'leaks, card', bool(CARD), ', music', MUSIC)
