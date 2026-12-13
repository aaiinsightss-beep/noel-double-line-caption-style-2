"""usage: python align.py base.mp4 cut/words.json cut/words_fa.json   (run after transcribe.py, before groups.txt)
Forced-align the transcript words to the audio (torchaudio wav2vec2 960h) -> cut/words_fa.json [{w,s,e}].
Whisper word times run early after pauses (editor: captions come before the words); CTC alignment is frame-exact (20 ms)."""
import json, re, subprocess, sys, numpy as np, torch, torchaudio
import torchaudio.functional as F
src, wj, out = sys.argv[1], sys.argv[2], sys.argv[3]
W = json.load(open(wj, encoding='utf-8'))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
wav = torch.from_numpy(np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0)[None]
B = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
model = B.get_model().eval(); labels = B.get_labels(); idx = {c: i for i, c in enumerate(labels)}
with torch.inference_mode():
    em, _ = model(wav)
em = torch.log_softmax(em, -1)
ratio = wav.shape[1] / em.shape[1] / 16000            # seconds per emission frame
words = [re.sub(r"[^A-Z']", '', w['w'].upper()) or 'A' for w in W]
toks = [idx[c] for wd in words for c in wd]
ali, sc = F.forced_align(em, torch.tensor([toks], dtype=torch.int32), blank=0)
spans = F.merge_tokens(ali[0], sc[0].exp())
res, k = [], 0
for w, wd in zip(W, words):
    s = spans[k:k + len(wd)]; k += len(wd)
    res.append({'w': w['w'], 's': round(s[0].start * ratio, 3), 'e': round(s[-1].end * ratio, 3), 'ws': w['s']})
# a word whose span holds a silent run >= 0.3 s really starts after it (e.g. "having" after a pause at 26.2-26.66)
env = torch.sqrt(torch.nn.functional.avg_pool1d(wav[None] ** 2, 160, 160)[0, 0]).numpy()
db = 20 * np.log10(env + 1e-9); thr = np.percentile(db, 15) + 8
for r in res:
    seg = db[int(r['s'] * 100):int(r['e'] * 100)] < thr; run = best = bend = 0
    for j, q in enumerate(seg):
        run = run + 1 if q else 0
        if run > best: best, bend = run, j
    if best >= 30: r['s'] = round(r['s'] + (bend + 1) / 100, 3)
json.dump(res, open(out, 'w', encoding='utf-8'), indent=0)
for r in res: print(f"{r['w']:>14} whisper {r['ws']:6.2f}  aligned {r['s']:6.2f}  d {r['s']-r['ws']:+.2f}")
