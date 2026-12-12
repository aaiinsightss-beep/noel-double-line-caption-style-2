"""Noel Double Line Caption-Style 2: build the HyperFrames project from project.json + cut/words.json + groups.txt.
usage: python build.py <project_dir>            (env QC=1: captions only - no camera, whip, leaks or card - for qc.py)
Writes <project_dir>/hf/index.html, hf/compositions/captions.html, pieces.json and qc.json.

The caption DNA (measured on the editor's references "5280 Ad 2 v3" + "Client Testimonials v1", see references/DNA.md):
  Montserrat caps, white.  State 1 = the phrase alone in ExtraBold, sized to 755 px wide (short words get huge).
  State 2 = when the next phrase is spoken, line 1 turns Light (100 px, or 755 px wide if longer) on the same centre
  and line 2 lands ExtraBold (same fit rule, max 150 px) 28 px under line 1's baseline.  Each state fades in over
  3 frames (35/70/100 %), line 2 one frame behind; a caption clears one frame before the next.  Dark soft drop shadow.
  A-roll: line-1 centre y 1151 (chest).  B-roll: block centred on y 960 and 1.2x (editor's note).
Change numbers only on an editor note; each one is explained in references/CODE.md."""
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
LEAD = 2            # frames: fade starts 2 f early so the line is fully on at its word (reference: median 0.00 s)
HOLD = 0.45         # s a caption stays after its last word when the speaker pauses

# --- style (measured on the references at 1080x1920) ---
F_DIR = os.path.join(HF, 'assets', 'fonts')
TR_B, TR_L = -0.03, -0.05        # tracking (em) ExtraBold / Light
THIN = 100                       # Light line size (cap 70 px)
FIT = 755                        # line width target (THE CHEAPEST, BECAUSE, DIFFERENT ... all 755 px)
MINB, MAXW = 82, 980             # bold size floor, absolute max width
MAXB1, MAXB2 = 210, 150          # size ceiling: phrase alone (BECAUSE ~210) / line 2 (6 DAYS, PROMISE ~150)
GAP = 28                         # line-1 baseline -> line-2 cap top (px at A-roll scale)
Y1_A = C.get('y_aroll', 1151)    # line-1 cap middle on A-roll
SCALE_B = C.get('scale_broll', 1.2)
BRIGHT = C.get('bright_luma', 125)
CAP_L, CAP_B = 0.70, 0.70        # cap height / size (Light, ExtraBold)

def fi(t): return int(round(t * FPS))
def norm(s): return re.sub(r"[^a-z0-9]", '', s.lower())

_fonts = {}
def width(text, weight, size):
    f = _fonts.setdefault(weight, ImageFont.truetype(os.path.join(F_DIR, f'Montserrat-{weight}.ttf'), 200))
    l, t, r, b = f.getbbox(text)
    tr = TR_B if weight == 'ExtraBold' else TR_L
    return (r - l) / 200 * size + tr * size * (len(text) - 1)

def bold_size(text, k=1.0, mx=210):
    s = FIT * k / width(text, 'ExtraBold', 1)
    if s < MINB * k: s = min(MINB * k, MAXW / width(text, 'ExtraBold', 1))
    return round(min(s, mx * k), 1)

def thin_size(text, k=1.0):
    # reference: Light 100 px, but a long line shrinks to the same 755 px width ("CONTRACTOR STARTS", "AND END UP WITH")
    return round(min(THIN * k, FIT * k / width(text, 'Light', 1)), 1)

# --- transcript + fixes for what whisper misheard ({"from": [spoken tokens], "to": [caption words]}) ---
W = json.load(open(os.path.join(P, C.get('words', 'cut/words.json')), encoding='utf-8'))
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
    """caption edges sit on cuts: an edge up to 7 f before / 4 f after a cut moves onto it"""
    for c in CUTS:
        cf = fi(c)
        if cf - 7 <= f <= cf + 4: return cf
    return f

for n, g in enumerate(groups):
    raw = max(0, fi(g['l1'][0][1]) - LEAD)
    g['f0'] = snap(raw); g['late'] = g['f0'] > raw
    g['f2'] = max(g['f0'] + 2, fi(g['l2'][0][1]) - LEAD) if g['l2'] else None
for n, g in enumerate(groups):
    nxt = groups[n + 1]['f0'] if n + 1 < len(groups) else NF
    last = (g['l2'] or g['l1'])[-1][2]
    end = min(nxt - 1, fi(last + HOLD))
    c = [fi(x) for x in CUTS if end - 1 <= fi(x) <= end + 7 and fi(x) <= nxt - 1]
    g['f1'] = c[0] if c else end
    if g['f2'] is not None and g['f2'] >= g['f1'] - 2: g['f2'] = None   # no room: never show line 2 for <2 f

# pieces: a group crossing an A-roll / b-roll cut is split so each piece has one layout (no re-fade at the split)
pieces = []
for n, g in enumerate(groups):
    bounds = [g['f0']] + [fi(c) for c in CUTS if g['f0'] < fi(c) < g['f1'] and is_b((fi(c) - 0.5) / FPS) != is_b((fi(c) + 0.5) / FPS)] + [g['f1']]
    for j, (a, b) in enumerate(zip(bounds, bounds[1:])):
        if b - a < 1: continue
        pieces.append({'g': n, 'a': a, 'b': b, 'first': j == 0, 'late': g['late'], 'mode': 'b' if is_b((a + 0.5) / FPS) else 'a',
                       'l1': clean(' '.join(w for w, *_ in g['l1'])), 'l2': clean(' '.join(w for w, *_ in g['l2'])),
                       'f2': g['f2']})

# bright shots behind a centred b-roll caption get a firmer glyph shadow (no box, no dimming - reference treatment)
import cv2
_cap = cv2.VideoCapture(os.path.join(P, C['video']))
for p in pieces:
    p['bright'] = False
    if p['mode'] != 'b': continue
    vals = []
    for fr_ in (0.2, 0.5, 0.8):
        _cap.set(cv2.CAP_PROP_POS_FRAMES, int(p['a'] + fr_ * (p['b'] - p['a'])))
        ok, im = _cap.read()
        if ok: vals.append(cv2.cvtColor(im[820:1110, 150:930], cv2.COLOR_BGR2GRAY).mean())
    p['luma'] = round(float(max(vals)), 1); p['bright'] = bool(p['luma'] > BRIGHT)

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')

rows, fades = [], []
for n, p in enumerate(pieces):
    kk = SCALE_B if p['mode'] == 'b' else 1.0
    s1b = bold_size(p['l1'], kk, MAXB1)
    s1t = thin_size(p['l1'], kk)
    s2 = bold_size(p['l2'], kk, MAXB2) if p['l2'] else 0
    gap = GAP * kk
    if p['mode'] == 'a':
        y1 = Y1_A
    elif p['l2'] and p['f2'] is not None:          # centre the finished two-line block on y 960
        y1 = 960 - (CAP_L * s1t + gap + CAP_B * s2) / 2 + CAP_L * s1t / 2
    else:
        y1 = 960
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
json.dump({'fps': FPS, 'frames': NF, 'video': C['video'], 'scale_broll': SCALE_B, 'gap': GAP, 'cap_l': CAP_L,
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

# --- camera (copied from the references; see references/MOTION_AND_MUSIC.md) ---
# opening: testimonial starts ~3x punched in and eases out in ~0.9 s (expo.out, heavy blur), captions ride along (#intro)
# A-roll: Ad 2 eases in ~1.25x over 0.9 s on an emphasis, holds, punches/eases back out at the next cut ("zooms")
# b-roll: slow linear push ~3 %/s (or pull-out) on shots with no camera move of their own ("push")
moves = []
if not QC:
    op = C.get('opening')
    if op:
        moves += [f'tl.fromTo("#intro", {{ scale: {op.get("scale", 2.2)} }}, {{ scale: 1, duration: {op.get("dur", 0.95)}, ease: "expo.out" }}, 0);',
                  f'tl.fromTo("#intro", {{ filter: "blur({op.get("blur", 18)}px)" }}, {{ filter: "blur(0px)", duration: {op.get("blur_dur", 0.45)}, ease: "power2.out" }}, 0);']
    for z in C.get('zooms', []):
        if 'set' in z: moves.append(f'tl.set("#cam", {{ scale: {z["set"]} }}, {z["t"]});')
        else: moves.append(f'tl.fromTo("#cam", {{ scale: {z["from"]} }}, {{ scale: {z["to"]}, duration: {z["dur"]}, ease: "{z.get("ease", "power2.inOut")}", immediateRender: false }}, {z["t"]});')
    rate = C.get('push_rate', 0.03)
    for a, b, d in C.get('push', []):
        zz = 1 + rate * (b - a)
        s0, s1 = (1, zz) if d > 0 else (zz, 1)
        moves.append(f'tl.fromTo("#cam", {{ scale: {s0:.4f} }}, {{ scale: {s1:.4f}, duration: {b - a:.4f}, ease: "none", immediateRender: false }}, {a});')
        moves.append(f'tl.set("#cam", {{ scale: 1 }}, {b});')
# whip-pan only where the LOCATION changes (reference 4.21 s outdoor -> kitchen, 26.15 s TV room -> kitchen): frames pre-built by
# whip.py (hf/assets/whip_<i>.mp4, 9 frames from cut-4) and laid over the camera layer; captions stay sharp above it
WHIPS = [] if QC else C.get('whips', [])
whip_tags = ''.join(f'\n        <video class="clip whip" src="assets/whip_{i}.mp4" data-start="{(fi(T) - 4) / FPS:.5f}" data-duration="{9 / FPS:.5f}" data-track-index="{8 + i}" muted></video>'
                    for i, T in enumerate(WHIPS))
# light leaks at section changes (reference 11.3 s b-roll -> face, 30.9 s face -> b-roll): made by make_leak.py, screen blend,
# brightest frame on the cut
LK = C.get('leak', {'src': 'leak_a.mp4', 'peak': 6, 'len': 12})
LEAKS = [] if QC else C.get('leaks', [])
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
OI, OC = C.get('opening', {}).get('origin', [540, 700]), C.get('cam_origin', [540, 720])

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
      #intro {{ position: absolute; inset: 0; transform-origin: {OI[0]}px {OI[1]}px; }}
      #cam {{ position: absolute; inset: 0; overflow: hidden; transform-origin: {OC[0]}px {OC[1]}px; }}
      #base {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      .whip {{ position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; }}
      #captions {{ position: absolute; inset: 0; z-index: 2; }}
      #follow {{ position: absolute; inset: 0; z-index: 3; }}
      .leak {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; mix-blend-mode: screen; z-index: 4; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920" data-fps="{C.get('fps', '24000/1001')}">
      <div id="intro">
        <div id="cam">
          <video id="base" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true"></video>
        </div>{whip_tags}
        <div id="captions" data-composition-id="captions" class="clip" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="captions"></div>
      </div>{leak_tags}{card_tag}{music_tag}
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
      len(WHIPS), 'whips,', len(LEAKS), 'leaks, card', bool(CARD), ', music', MUSIC)
