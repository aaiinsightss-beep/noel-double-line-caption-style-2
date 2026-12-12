# Lessons from 5280 AD 1 (2026-12-12): what each round fixed

The job: caption the editor's Premiere sequence "5280 AD 1 - Broll v4" (52.2 s, 1080x1920, 23.976) like his two references
("Ad 2 v3.mp4" and "Client Testimonials v1.mp4", both in `E:\Diksha Podcast\Episode 3 Tushar\Raw\`), in HyperFrames,
then music + camera moves, QC'd. Four renders; v4 became `5280_AD1_Final.mp4`.

## v1 - captions + music + zooms
Built from the measured DNA (DNA.md). QC found and fixed before sending:
- **Two disabled b-roll clips** on V3 (9.968, 11.220). The first build treated them as b-roll → those captions went to the
  b-roll layout (centred, big) over Noel's face. **Fix:** `premiere_info.jsx` prints `[OFF]`; `broll_clips` lists enabled clips only.
- **Blank frame on a state switch and on a piece split:** GSAP `tl.set` at exactly `f/FPS` was missed by the seek
  (5-decimal rounding). **Fix:** every set at `(f - 0.02)/FPS`.
- **Captions split at every b-roll→b-roll cut:** harmless but caused a 1-frame miss. **Fix:** split only where the layout
  (A-roll ↔ b-roll) changes.
- **A caption snapped later onto a cut** faded in → its word was late. **Fix:** held-to-cut captions appear at 100 % (no fade).
- Music first at −22 dB measured 2.5 dB quieter than Ad 2's bed → **−18.5 dB** (bed −21.8 vs −21.4).

## v2 - editor notes: "no punctuation", "add the Instagram follow animation", "check the captions against the reference again, something is off"
- **Punctuation** stripped on screen (`clean()`), apostrophes/hyphens kept.
- **Follow card:** the HyperFrames overlay made for Ad 2 (`E:\Noel chodna 3\Ad v2\follow_overlay`) turned into a
  sub-composition (`assets/follow_card/follow.html`); in at 45.75 s so it is settled on "follow" (46.18) and the tap lands on
  "Instagram" (47.04); exit moved from 3.7 s to 3.15 s so it is gone before the 49.258 cut.
- **What was "off"** (found with a side-by-side sheet, reference vs ours):
  1. the Light line stayed 100 px when long; the reference **shrinks it to 755 px** ("CONTRACTOR STARTS").
  2. our line 2 was often **one short word** (ALONE, COSTS, ROOM, TIPS) → blown up to the 150 px ceiling, unbalanced. The
     reference's line 2 is a **2–3 word continuation**. Regrouped (e.g. "A BATHROOM YOU | HATE WALKING INTO").
  3. after (1), some line 1s got tiny (60 px) → re-split so every size is ≥ ~80 px (line 1 ≤ ~16 characters).
- Bright b-roll (white walls): **firmer glyph shadow** when luma behind the text > 125. No pool/box (the reference has none;
  the minimal-short-form-editor testimonial review rejected scrims).

## v3 - editor: "cuts to b-roll and between b-roll feel cut"
- Checked first that it was not a render fault: every frame of the render matched the export at every cut.
- Reference study (every cut, 4 frames before / 5 after): mostly hard cuts, each **starting a new caption**; at section
  changes a **golden light leak** (11.3 s, 30.9 s) and a **whip-pan** on location changes (4.2 s, 26.2 s).
- Added leaks at 20.687 / 32.658 / 43.293 from the editor's own pack (premiere-reel-builder recipe: 165 %, add/screen).
  The pack's white→orange leak (4.96 s) left a **red haze** for 4 frames → only the golden one (9.88 s) is used.
- Added two whips (8.884, 49.258) - built too small (120 px slide), see v4.

## v4 - editor: "the blurry left-to-right slide (after the follow card) looks pointless; leaks are good"
- Frame-by-frame look at the reference whips: a **full-frame pan** (~half a frame), **mirrored copies** fill the gap, and
  it is used **only where the location changes**.
- Removed the 49.258 whip (same truck shot: plain punch-out). Rebuilt 8.884 (outdoor → indoor, the same moment the
  reference uses it, right before "BECAUSE").
- First rebuild tries failed in the renderer: `-webkit-box-reflect` does not render, and extra `<video>` copies of the
  footage (even a separate short file) made the main video **render black for one frame** on the cut. **Fix:** pre-build the
  9 whip frames with OpenCV (`whip.py`) and lay that clip over the camera layer.

## Process lessons
- The user wants: look at the references hard, copy them (fonts, sizes, timing, shadow), QC everything (shadows, typos,
  timing), then send the final. Explain what was found in the reference when changing something.
- Always look at a still sheet before a full render; snapshot transition frames before rendering.
- The editor renames the delivered file (`5280_AD1_Final.mp4`): never assume the last version's filename still exists.
