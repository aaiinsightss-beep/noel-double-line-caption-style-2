"""Measure tempo, key and the music bed level under the voice for every .mp4 in a folder (references, or your render).
usage: python music_an.py <folder>   - bed_dB = speech-gap level vs the loud 90th percentile (Ad 2 -21.4, Testimonial -15.2)."""
import subprocess, glob, os, sys, numpy as np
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
rows = []
for p in sorted(glob.glob(os.path.join(sys.argv[1] if len(sys.argv) > 1 else 'refvid', '*.mp4'))):
    x = load(p)
    if len(x) < SR*3: continue
    dur = len(x)/SR
    full = env(x); sub = env(band(x,35,90)); bass = env(band(x,90,250)); voice = env(band(x,300,3000)); air = env(band(x,6000,10000))
    db = lambda a: 20*np.log10(a+1e-9)
    # frames where the voice band is quiet = gaps between words: what is left there is mostly music / sfx
    thr = np.percentile(voice, 25); gap = voice <= thr
    bed = db(np.median(full[gap])) - db(np.percentile(full, 90))
    bpm, conf = tempo(x)
    k, kc = key(band(x, 60, 2000))
    rows.append((os.path.basename(p)[:2], dur, bpm, conf, bed, db(np.median(sub))-db(np.median(voice)), db(np.median(bass))-db(np.median(voice)), db(np.median(air))-db(np.median(voice)), k, kc))
print('id  dur  bpm  conf  bed_dB  sub-voice  bass-voice  air-voice  key')
for r in rows: print('%s %5.1f %5.1f %4.2f %6.1f %8.1f %8.1f %8.1f  %s (%.2f)' % r)
a = np.array([[r[2],r[3],r[4],r[5],r[6],r[7]] for r in rows])
print('median bpm %.1f  bed %.1f dB  sub %.1f  bass %.1f  air %.1f' % (np.median(a[:,0]), np.median(a[:,2]), np.median(a[:,3]), np.median(a[:,4]), np.median(a[:,5])))
