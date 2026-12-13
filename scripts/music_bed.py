"""Music bed for a Noel Double Line Caption-Style 2 project (track + levels from project.json "music").
EQ makes room for the voice, bed sits at the references' level under the voice and dips under speech,
breathing up in the gaps. Writes hf/assets/music_bed.wav (48 kHz stereo, full video length).
usage: python music_bed.py <project_dir> [bed_db]"""
import json, subprocess, sys, os
import numpy as np
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
C = json.load(open(os.path.join(D, 'project.json'), encoding='utf-8')); M = C['music']
SRC = os.path.join(D, M['track'])
DUR, SR = float(C['duration']), 48000
BED_DB = float(sys.argv[2]) if len(sys.argv) > 2 else M.get('bed_db', -21)   # aim: final_qc prints ~21 dB under the voice (soft underscore ~-18.5, dense beat ~-26)
DUCK_DB = M.get('duck_db', -4.0)  # extra dip while the speaker talks
ATT, REL, GAP = 0.10, 0.45, 0.40
FADE_OUT = 2.0

af = (f'atrim=0:{DUR + 0.5:.3f},asetpts=PTS-STARTPTS,aresample={SR},highpass=f=40,'
      f'equalizer=f=300:t=q:w=1:g=-2,equalizer=f=2800:t=q:w=1.2:g=-4,equalizer=f=5000:t=q:w=1:g=-1.5,'
      f'volume={BED_DB}dB,afade=t=in:d=0.3,afade=t=out:st={DUR - FADE_OUT:.3f}:d={FADE_OUT}')
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-af', af, '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
m = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
n = int(round(DUR * SR)); m = np.vstack([m, np.zeros((max(0, n - len(m)), 2), np.float32)])[:n]

W = json.load(open(os.path.join(D, C.get('words', 'cut/words.json')), encoding='utf-8'))
reg = []
for w in W:
    if reg and w['s'] - reg[-1][1] < GAP: reg[-1][1] = max(reg[-1][1], w['e'])
    else: reg.append([w['s'], w['e']])
target = np.ones(n, np.float32)
g = 10 ** (DUCK_DB / 20)
for a, b in reg: target[int(a * SR):int(b * SR)] = g
# one-pole smoothing: fast down (attack), slow up (release); run per 10 ms block for speed
blk = SR // 100; tb = target[:len(target) // blk * blk].reshape(-1, blk).min(1)
env = np.empty_like(tb); v = 1.0
ka, kr = 1 - np.exp(-0.01 / ATT), 1 - np.exp(-0.01 / REL)
for i, t in enumerate(tb):
    v += (t - v) * (ka if t < v else kr); env[i] = v
env = np.repeat(env, blk); env = np.concatenate([env, np.full(n - len(env), env[-1])])
m *= env[:, None]
os.makedirs(os.path.join(D, 'hf', 'assets'), exist_ok=True)
out = os.path.join(D, 'hf', 'assets', 'music_bed.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', out],
               input=m.astype(np.float32).tobytes(), check=True)
print('wrote', out, 'bed', BED_DB, 'dB, duck', DUCK_DB, 'dB over', len(reg), 'speech regions')
