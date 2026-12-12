"""Measure music: candidates (tempo, key, hats, low end, 5 s energy curve, brightness, busyness) and the music level of
reference videos (gap level = what is left between words, vs the loud speech peaks).
usage: python music_rank.py tracks <folder of mp3>      python music_rank.py level <video or wav> [...]"""
import sys, glob, os
import subprocess, glob, os, numpy as np
from scipy import signal
SR = 22050
NOTES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
MAJ = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
MIN = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def load(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)
def band(x, lo, hi):
    sos = signal.butter(4, [lo, hi], btype='band', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def env(x, hop=512):
    n = len(x)//hop; return np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12)
def tempo(x):
    f, t, S = signal.stft(x, SR, nperseg=1024, noverlap=1024-256)
    M = np.log1p(50*np.abs(S)); flux = np.maximum(0, np.diff(M, axis=1)).sum(0); flux -= flux.mean()
    ac = np.correlate(flux, flux, 'full')[len(flux)-1:]; fps = SR/256
    best, bv = 0, -1
    for bpm in np.arange(60, 181, 0.5):
        lag = 60/bpm*fps; v = sum(ac[int(round(lag*k))] for k in (1,2,4) if int(round(lag*k)) < len(ac))
        if v > bv: best, bv = bpm, v
    return best, bv/(ac[0]+1e-9)
def key(x):
    f, t, S = signal.stft(x, SR, nperseg=8192, noverlap=4096); P = np.abs(S)**2
    ch = np.zeros(12)
    for i, fr in enumerate(f):
        if 60 < fr < 2000: ch[int(round(69+12*np.log2(fr/440)))%12] += P[i].mean()
    ch = ch/ch.sum(); best = (-2,'')
    for k in range(12):
        for nm, prof in (('major',MAJ),('minor',MIN)):
            c = np.corrcoef(np.roll(prof,k), ch)[0,1]
            if c > best[0]: best = (c, NOTES[k]+' '+nm)
    return best[1], best[0]

from scipy import signal as _sg
db = lambda a: 20*np.log10(a+1e-9)
def gap_level(p):
    x = load(p); full = env(x); voice = env(band(x, 300, 3000)); gap = voice <= np.percentile(voice, 25)
    return db(np.median(full[gap])) - db(np.percentile(full, 90))
if sys.argv[1] == 'level':
    for p in sys.argv[2:]: print('%-40s gap level %.1f dB' % (os.path.basename(p), gap_level(p)))
else:
    for p in sorted(glob.glob(os.path.join(sys.argv[2], '*.mp3'))):
        x = load(p); e = env(x, 2205)
        blocks = [db(np.sqrt((e[i:i+50]**2).mean())) for i in range(0, len(e)-50, 50)]
        hat = db(np.median(env(band(x, 6000, 10000)))) - db(np.median(env(x)))
        low = db(np.median(env(band(x, 35, 120)))) - db(np.median(env(x)))
        bpm, conf = tempo(x); k, _ = key(band(x, 60, 2000))
        y = x[:SR*100]; f, t, Z = _sg.stft(y, SR, nperseg=2048, noverlap=1536); A = np.abs(Z)
        cent = np.median((f[:, None]*A).sum(0)/(A.sum(0)+1e-9))
        flux = np.maximum(0, np.diff(np.log1p(50*A), axis=1)).sum(0); pk, _ = _sg.find_peaks(flux, height=np.median(flux)+2*np.std(flux), distance=4)
        print('%-32s bpm %5.1f %-9s hats %5.1f low %5.1f centroid %5.0f onsets/s %.1f | 5s RMS: %s' % (os.path.basename(p)[:-4], bpm, k, hat, low, cent, len(pk)/(len(y)/SR), ' '.join('%d' % v for v in blocks[:20])))
