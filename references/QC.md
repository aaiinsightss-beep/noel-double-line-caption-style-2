# QC

## 1. Captions-only pass (`QC=1 python build.py .` → render → `python qc.py . out/qc.mp4 out/qc_sheet.jpg`)
Diffs the render against the export per frame (|diff| > 45 in y 700-1500 = text on screen).
- **timing problems**: text missing / text where none should be / line 2 early / line 2 missing.
  Known false positive: "line 2 early" right under a big single-word state 1 (its shadow reaches the line-2 band) - check
  that frame on the sheet. Anything else: fix.
- **late words**: a line not fully on by its word + 1 f. Only acceptable for the first word of the video at frame 0 or a
  caption snapped onto a cut ≤ 7 f after its word.
- **cut-off words** / **captions up > 0.3 s early**: must be none.
- **sheet**: one still per state. Check every word for typos, sizes ≥ ~80 px, no text on the face, readable on bright b-roll.

## 2. Final file
- `python final_qc.py . out/<name>.mp4`: frames render = export; black frames 0; audio offset 0 samples; music ~21 dB under
  the voice; strips `final_leak*.jpg` - the cut frame (+0) fully covered, tint gone by +3.
- `python zoomscan.py . out/<name>.mp4`: "1-frame flashes: none", "b-roll frames zoomed: none" (exit 0). Scale steps only
  happen on cuts; leak frames are skipped.

## 3. Side by side with the reference
Same kinds of moments, reference vs ours (single bold / two-line / b-roll / big word). If anything reads differently
(sizes, weights, gap, shadow), measure again (DNA.md) before sending.
