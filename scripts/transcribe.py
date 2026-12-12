"""Word-level transcript of a video (faster-whisper, CPU). Decodes audio with ffmpeg (avoids the PyAV/faster-whisper
version clash). Usage:  python transcribe.py <video> <out_dir> [model=small.en]
Writes out_dir/words.json  [{w,s,e}]   out_dir/sentences.json [{n,start,end,text,words}]   out_dir/transcript.txt"""
import sys, os, json, re, subprocess
import numpy as np
# keep the model cache on F: (C: is nearly full)
if os.path.isdir(r"F:\hf-cache"):
    os.environ.setdefault("HF_HOME", r"F:\hf-cache")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
model_name = sys.argv[3] if len(sys.argv) > 3 else "small.en"
os.makedirs(out, exist_ok=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
model = WhisperModel(model_name, device="cpu", compute_type="int8")
segs, _ = model.transcribe(audio, word_timestamps=True, beam_size=5, condition_on_previous_text=False, vad_filter=False)
words = []
for s in segs:
    for w in s.words:
        words.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})

# snap onsets forward out of silence (10 ms envelope)
env = np.sqrt(np.convolve(audio ** 2, np.ones(160) / 160, mode="same"))[::160] + 1e-9
db = 20 * np.log10(env)
thr = np.percentile(db, 20) + 10
for w in words:
    i = int(w["s"] * 100)
    j = i
    while j < min(len(db) - 1, int(w["e"] * 100)) and db[j] < thr:
        j += 1
    if j > i and (j - i) < 30:
        w["s"] = round(j / 100, 3)
for a, b in zip(words, words[1:]):
    if b["s"] <= a["s"]:
        b["s"] = round(a["s"] + 0.02, 3)

sents, cur = [], []
for w in words:
    cur.append(w)
    if re.search(r"[.?!]$", w["w"]):
        sents.append(cur); cur = []
if cur: sents.append(cur)
S = [{"n": i + 1, "start": s[0]["s"], "end": s[-1]["e"], "text": " ".join(x["w"] for x in s), "words": s} for i, s in enumerate(sents)]
json.dump(words, open(os.path.join(out, "words.json"), "w", encoding="utf-8"), indent=0)
json.dump(S, open(os.path.join(out, "sentences.json"), "w", encoding="utf-8"), indent=1)
with open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8") as fh:
    for s in S:
        fh.write(f"s{s['n']:02d} [{s['start']:7.3f}-{s['end']:7.3f}] {s['text']}\n")
    fh.write("\nWORDS:\n" + "\n".join(f"{x['s']:7.3f}-{x['e']:7.3f}  {x['w']}" for x in words))
print(len(words), "words,", len(S), "sentences ->", out)
