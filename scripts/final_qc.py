"""QC the FINAL render (camera moves, whips, leaks, card, music on) against the base export.
usage: python final_qc.py <project_dir> <render.mp4> [out_prefix]
Checks: frame count = export, no black frames (blackdetect), no black side bands around whips, audio offset 0 samples,
music level (bed_dB like music_an: target ~-21 for Ad 2 style), loudness; writes strips of -4..+5 frames around every
whip, leak and the card window, plus a camera-move sheet. LOOK at the strips (a leak's tint must clear by +3)."""
import cv2, json, sys, os, subprocess, re, numpy as np
from PIL import Image, ImageDraw
P = os.path.abspath(sys.argv[1]); R = sys.argv[2]; OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(P, 'final')
C = json.load(open(os.path.join(P, 'project.json'), encoding='utf-8'))
num, den = (C.get('fps', '24000/1001') + '/1').split('/')[:2]; FPS = float(num) / float(den)
r, b = cv2.VideoCapture(R), cv2.VideoCapture(os.path.join(P, C['video']))
print('frames render', int(r.get(7)), 'export', int(b.get(7)), 'OK' if int(r.get(7)) == int(b.get(7)) else 'MISMATCH')
bd = subprocess.run(['ffmpeg', '-v', 'info', '-i', R, '-vf', 'blackdetect=d=0.01:pix_th=0.08', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('black frames:', bd.count('black_start'))

def strip(center, name, ks=range(-4, 6)):
    f0 = round(center * FPS); ims, bands = [], []
    for k in ks:
        r.set(1, f0 + k); ok, x = r.read()
        if not ok: continue
        if (x.mean(axis=(0, 2)) < 8).sum() > 20: bands.append(f0 + k)
        im = Image.fromarray(cv2.cvtColor(x, cv2.COLOR_BGR2RGB)).resize((135, 240)); ImageDraw.Draw(im).text((2, 2), f'{k:+d}', fill='yellow'); ims.append(im)
    S = Image.new('RGB', (135 * len(ims), 240)); [S.paste(im, (i * 135, 0)) for i, im in enumerate(ims)]
    S.save(f'{OUT}_{name}.jpg', quality=85)
    return bands
for i, T in enumerate(C.get('whips', [])): print(f'whip {T}: black side bands', strip(T, f'whip{i}') or 'none')
for i, T in enumerate(C.get('leaks', [])): strip(T, f'leak{i}')
if C.get('card'): strip(C['card']['at'] + 1.5, 'card', range(-36, 48, 12))
print('strips written:', OUT + '_*.jpg')

SR = 16000
def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
x, y = pcm(R), pcm(os.path.join(P, C['video']))
cc = np.correlate(x[SR * 10:SR * 20], y[SR * 10 - 800:SR * 20 + 800], 'valid'); print('audio offset (samples):', 800 - int(np.argmax(cc)))
n = min(len(x), len(y)); db = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
print(f'music (render - export) {db(x[:n] - y[:n]):.1f} dB = {db(y) - db(x[:n] - y[:n]):.1f} dB under the voice')
lu = subprocess.run(['ffmpeg', '-i', R, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('loudness', ' '.join(re.findall(r'(I:\s+[-\d.]+ LUFS|Peak:\s+[-\d.]+ dBFS)', lu)[-2:]))
