# One-shot checklist (so v1 = the approved Post 7 v5)

`<S>` = skill `scripts/`, run from the project folder (e.g. `D:\Noel 5280 New\_captions_post9\`).

## Inputs
- [ ] The right sequence: `premiere_info.jsx` dumps the ACTIVE sequence - check its name; for another one, find it by name
      (`app.project.sequences[k].name.indexOf(...)`). Every **[OFF]** clip is excluded from `broll_clips`.
- [ ] `base.mp4` = the export; duration = sequence end, `frames` noted (ffprobe nb_frames).
- [ ] `python <S>/transcribe.py base.mp4 cut`; read every word; misheard words → `fixes` (brand words: second pass with an
      `initial_prompt`, e.g. '5280 Basements & Renovations').
- [ ] **`python <S>/align.py base.mp4 cut/words.json cut/words_fa.json`** - never skip (whisper is 0.2-0.6 s early).
      Spot-check 3 words after pauses against the audio if anything looks odd.
- [ ] `project.json` copied from `examples/5280-post7/project.json`; edit duration, frames, broll_clips, aroll_cuts, fixes,
      leaks, music. Music = **this video's own track** (the editor's pick; never the previous video's).

## groups.txt
- [ ] `python <S>/shots.py .` → words per shot. **Each shot starts a new block.** Group inside shots only.
- [ ] line 1 2-4 words (≤ ~16 chars), line 2 2-3 words; single-line blocks for short clauses / one strong word.
- [ ] `python <S>/build.py .` runs (it stops on a block over a cut, a missing word, or non-aligned words); then
      `pieces.json`: every `s1b/s1t/s2` ≥ ~80.

## Motion
- [ ] `"zooms": "auto"`; read `zooms.json` - each zoom starts on a caption, every A-roll stretch ends at 1.0 before its cut.
      Move one onto a punchier line by hand if needed (build.py validates hand lists too).
- [ ] No `push`, `opening` or `whips` keys (build.py refuses them). No zoom on b-roll; no leak between two b-roll shots.
- [ ] `leaks` on 2-4 topic changes, on the cut that starts the new topic. `shade` default on.

## QC before the editor sees it
- [ ] `QC=1` build → render → `qc.py`: no early/late words; LOOK at the sheet (typos, sizes, face clear, bright b-roll).
- [ ] Full render → `final_qc.py` (frames = export, black 0, audio offset 0, music ~21 dB under) → `zoomscan.py`
      (no flashes, no zoomed b-roll). Look at the leak strips: cut frame fully covered.
- [ ] Deliver: the client's Final folder (very final → `Final\Final`), what changed, what was not verified.
