# QC

## 1. Captions-only pass (`QC=1 python build.py .` → render → `python qc.py . out/qc.mp4 out/qc_sheet.jpg`)
Diffs the render against the export per frame (|diff| > 45 in y 700-1500 = text on screen).
- **timing problems**: text missing / text where none should be / line 2 early / line 2 missing, with times.
  Harmless (reference does the same): "text missing" on a state-switch frame (thin line at 35 %), "line 2 early" right
  under a giant state-1 line (its shadow reaches the line-2 band). Anything else: fix.
- **late words**: a line not fully on by its word + 1 f. Acceptable only for a caption held onto a cut (Ad 1: "from"
  at 23.06 s, 4 f, held to the 23.232 b-roll cut).
- **cut-off words** / **captions up > 0.3 s early**: fix.
- **sheet**: one still per state at full opacity. Check every word for typos, sizes ≥ ~80 px, no text on the face,
  readability on bright b-roll, the card not touching captions.

## 2. Transition snapshots (before the full render)
`npx hyperframes snapshot --at <cut-5f ... cut+6f> --no-end -o ../chk/tr` and tile: whip smear + mirrored copies, leak
peak on the cut and clear by +3, no tint left, no black.

## 3. Final file (`python final_qc.py . out/<name>.mp4`)
- frames render = export (1252 for Ad 1); black frames 0; whip side bands none;
- audio offset 0 samples (voice in sync with the export);
- music ~21 dB under the voice (Ad 1: 21.0), loudness ~−16 LUFS, peak < −1 dBFS;
- strips `final_*.jpg` around each whip, leak, card: look at them.

## 4. Side by side with the reference
Same moments, reference vs ours, 4 columns (single bold / two-line A-roll / b-roll / big word). If anything reads
differently (sizes, weights, gap, shadow), measure again (DNA.md) before sending.

## Zoom scan (Post 7)
`python scripts/zoomscan.py <project> <render>`: per-frame scale vs the export. Must print no 1-frame flashes and no zoomed
b-roll frame; scale steps happen only on cuts. Leak frames are skipped (unmeasurable).
