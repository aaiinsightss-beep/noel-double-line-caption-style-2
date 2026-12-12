# One-shot checklist (so v1 is the final)

Paths below: `<S>` = skill `scripts/`, run from the project folder (e.g. `D:\Noel 5280 New\_captions_ad2\`).

## Before building
- [ ] Both references opened; same style as `DNA.md`? If new: run the DNA.md measurements first.
- [ ] `python <S>/pr.py <S>/premiere_info.jsx 30 > clips.txt`: right sequence active (the final b-roll version the editor
      names), every **[OFF]** clip excluded from `broll_clips`, V1 edges into `aroll_cuts`.
- [ ] Export (`premiere_export.jsx`, OUT set, timeout 600) → `blackdetect` 0, duration = sequence end, frames noted.
- [ ] `python <S>/transcribe.py base.mp4 cut`; read every word. Brand words / numbers ("5280") re-checked:
  ```python
  from faster_whisper import WhisperModel   # decode with ffmpeg -> numpy like transcribe.py
  m = WhisperModel('small.en', device='cpu', compute_type='int8')
  segs, _ = m.transcribe(audio, word_timestamps=True, initial_prompt='5280 Basements & Renovations, Denver basement remodel')
  ```
- [ ] `y_aroll`: look at an A-roll frame - line-1 cap middle on the chest, below the shirt logo, face clear (1151 for 5280).

## groups.txt
- [ ] line 1 2-4 words (≤ ~16 chars), line 2 2-3 words; single-line groups for short clauses / one strong word.
- [ ] Cuts fall on caption starts where the speech allows.
- [ ] Words exactly as spoken (no added words; `-word` to drop a filler); no need to type punctuation (stripped anyway).
- [ ] `python <S>/build.py .` runs (asserts every word); then read `pieces.json` sizes: every `s1b/s1t/s2` ≥ ~80.

## Extras (project.json)
- [ ] `opening` on (hook shot), 3-5 `zooms` on key A-roll lines (+ `set 1` on the next cut), `push` on still b-roll only.
- [ ] `leaks` on 2-3 section changes; `whips` only where the A-roll location changes.
- [ ] `card` if the CTA says "follow us": settled by "follow", tap on "Instagram", out before the next cut.
- [ ] Music: pick by DNA (slow, minor, no drums), `music_bed.py`, then rebuild.

## QC before the editor sees it
- [ ] `QC=1` build → render → `qc.py` → no unexplained problems; LOOK at the still sheet (typos, sizes, face, bright b-roll).
- [ ] Snapshot frames around each whip/leak/card before the full render.
- [ ] Full render → `final_qc.py`: frames = export, black 0, side bands none, audio offset 0, music ~21 dB under voice.
- [ ] A 4-column side-by-side (reference vs ours at matching states) looks like the same style.
- [ ] Send the path, what changed, and what was not verified.
