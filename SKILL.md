---
name: noel-double-line-caption-style-2
description: "Noel Double Line Caption-Style 2: the direct-response ad caption look of the editor's '5280 Ad 2 v3' + 'Client Testimonials v1' references (Montserrat CAPS; a phrase lands alone in ExtraBold sized to 755 px, then turns Light when the next phrase lands bold under it; 3-frame 35/70/100 % fades; dark drop shadow; b-roll captions centred and 1.2x), built in HyperFrames over a Premiere export, plus the reference's camera moves (opening blur zoom-out, eased emphasis zooms, b-roll push-ins), golden light leaks on section changes, a full-frame whip-pan on location changes, the Ad 2 Instagram follow card on 'follow us', a matched music bed, and frame-exact QC. Learned on 5280 Basements 'AD 1 - Direct Response Ad' (2026-12-12, 4 rounds). Use when the editor (Tahjib) asks for 'Noel double line caption style 2', 'caption style 2', 'captions like Ad 2 / the client testimonial', or a 5280 / Noel ad or testimonial reel in that look."
---

# Noel Double Line Caption-Style 2

A finished vertical ad in one pass: the editor's Premiere b-roll cut is exported, captioned in **HyperFrames** in the
measured two-state style, given the reference's camera moves, transitions, follow card and music, then QC'd frame by frame.
Delivered example: `examples/5280-ad1/` (5280 AD 1 v4, renamed by the editor to `5280_AD1_Final.mp4`).

Read in this order before touching anything:
1. this file (the look, the one-shot workflow, the hard rules);
2. `references/LESSONS.md`: **what each of the 4 review rounds fixed** - the mistakes not to repeat;
3. `references/CODE.md`: how `build.py` turns words + groups into HTML/CSS/GSAP, line by line;
4. `references/ONE_SHOT.md`: the checklist that makes the first render the final one;
5. `references/DNA.md` (every measurement and how it was taken), `TRANSITIONS.md`, `MOTION_AND_MUSIC.md`, `QC.md`.

**Order of authority:** the editor's notes for this video → this file → `references/*.md`.
Related: `noel-double-caption-style-1` (the Who We Are look: Montserrat + Playfair italic, hard cuts) - a different style.

## The look

![anatomy](docs/img/anatomy.jpg)

| | A-roll (talking head) | B-roll |
|---|---|---|
| Font | Montserrat **CAPS**, white. Bold = **ExtraBold 800**, tracking **−0.03em**. Thin = **Light 300**, tracking **−0.05em** | same |
| State 1 (first phrase spoken) | line 1 alone in **ExtraBold**, sized so it is **755 px wide** (short words get huge: BECAUSE ≈ 155 px), floor 82 px (then max 980 px wide), ceiling 210 px | ×1.2 |
| State 2 (next phrase spoken) | line 1 **switches to Light 100 px** (or 755 px wide if longer) **on the same centre**; line 2 lands **ExtraBold**, same 755 fit, ceiling **150 px**, its cap top **28 px under line 1's baseline** | ×1.2 |
| Place | x centred; **line-1 cap middle y 1151** (chest, under the shirt logo); line 1 never moves | whole finished block **centred on y 960** |
| Motion | each state **fades in over 3 frames: 35 → 70 → 100 %**, line 2 **one frame behind**; a caption ends **one frame before** the next (one blank frame); nothing slides, scales or blurs | same |
| Timing | fade starts **2 frames before** the word, so the line is fully on **on** the word (reference median 0.00 s) | same |
| Shadow | dark, soft, dropped down-right: 3 stacked `text-shadow`s in em (tight edge + 0.07em drop + 0.12em soft); Light line gets a firmer edge | bright shots (luma > 125 behind the text) get a firmer set. **No box, no dimming** |
| Text | **no punctuation** (editor's note): apostrophes and hyphens stay (YOU'VE, HALF-FINISHED) | |

**Grouping** (`groups.txt`, `line 1 | line 2`), like the references:
- line 1 = 2–4 words that start the clause; line 2 = the **2–3 word continuation** ("CONTRACTOR STARTS | CUTTING CORNERS",
  "A BATHROOM YOU | HATE WALKING INTO"). A one-word line 2 only as a punch ("6 DAYS") or a long word ("TRANSFORMATIONS").
- About 1 group in 4 is line 1 only: a short clause, or one strong word alone ("BECAUSE", "ALONE", "FOREVER").
- Keep line 1 ≤ ~16 characters: longer lines shrink to fit 755 px and get small (keep every size ≥ ~80 px).
- **Cuts land on caption starts** wherever possible (in the reference every cut starts a new caption).

## Transitions, camera, card, music (all copied from the references)

- **Opening:** the whole frame (captions included) starts **2.2x** and eases out to 1.0 in **0.95 s expo.out** with an
  18 px blur clearing in 0.45 s (Testimonial reference: ~3x → 1 in 0.9 s).
- **A-roll emphasis zooms:** eased **1.0 → 1.22–1.28 in 0.9 s power2.inOut** on a key line, held, then a plain punch-out on
  the next cut (or 0.55 s expo.out if the next shot starts punched in). Captions are NOT zoomed. ~1 per A-roll stretch.
- **B-roll:** linear push **3 %/s** (a pull-out now and then) only on shots with no camera move of their own (`zoom_an.py`).
- **Light leaks** (editor: "good job"): the golden burn from the editor's 4K pack, 165 %, screen blend, **brightest frame on
  the cut**, clears in 3 frames - on **section changes only** (problem → solution, face → b-roll story, CTA start). 3 per 52 s.
- **Whip-pan:** ONLY when the **location** changes (outdoor → indoor). Full-frame: old shot pans ~half a frame left in 4 f
  with growing horizontal blur, new shot slides in from the right in 5 f with **mirrored copies** filling the gap; captions
  stay sharp. **Never on a same-location jump cut** (rejected as "pointless blur slide").
- All other cuts: **hard cuts** (as the reference). They feel intentional because each lands on a new caption.
- **Instagram follow card** (the Ad 2 HyperFrames overlay, `assets/follow_card/`): in on "follow us", tap → "Following" on
  "Instagram", out before the next cut. Sits above the captions (card 860–1056, captions from ~1110).
- **Music:** slow minor-key soft underscore, no hard beat (refs: 75–86 BPM, D/A minor). Ad 1: Pixabay 618654 (folk/inspiring,
  A minor, 79 BPM) at −18.5 dB with −4 dB ducking = bed −21.8 dB (Ad 2 −21.4), ~21 dB under the voice.

## One-shot workflow

Project folder in the client folder, no `[` `]` in the path, e.g. `D:\Noel 5280 New\_captions_<name>\`. `<S>` = `scripts/`.

1. **References** - same two refs → the DNA above stands. New refs → `references/DNA.md` §How to measure (`ref_study.py`).
2. **Premiere:** `python <S>/pr.py <S>/premiere_info.jsx 30` (every clip, **[OFF] = disabled - leave it out**); copy
   `premiere_export.jsx`, set `OUT`, run it (`timeout 600`). Check `blackdetect` = 0 and duration = sequence end.
3. **Transcript:** `python <S>/transcribe.py base.mp4 cut` → `cut/words.json`. Read it all; misheard words go in `fixes`
   ("cruise" → "crews"). Brand words: second pass with a prompt (see ONE_SHOT.md).
4. **project.json** from `examples/5280-ad1/project.json`: duration, frames, enabled `broll_clips`, `aroll_cuts` (V1 edges),
   `y_aroll` (look at a frame), `fixes`, `opening`, `zooms`, `push`, `whips`, `leaks`, `card`, `music`.
5. **groups.txt** by the grouping rules. `build.py` asserts every spoken word is used once, in order.
6. **Build:** `npx hyperframes init hf` once (or copy `hf/` skeleton), export → `hf/assets/base.mp4`;
   `python <S>/make_leak.py .`, `python <S>/whip.py .`, `python <S>/music_bed.py .`, then `python <S>/build.py .`;
   in `hf/`: `npx hyperframes check`.
7. **Captions QC pass:** `QC=1 python <S>/build.py .` → render → `python <S>/qc.py . out/qc.mp4 out/qc_sheet.jpg`; look at
   the sheet (typos, sizes ≥ 80 px, face clear, bright b-roll readable). Then `python <S>/build.py .` (full).
8. **Snapshot** transition frames before the full render (`npx hyperframes snapshot --at ...`), then render:
   `npx hyperframes render -o ../out/<name>_v1.mp4` (~3 min per 52 s).
9. **Final QC:** `python <S>/final_qc.py . out/<name>_v1.mp4` → frames = export, 0 black, 0 side bands, audio offset 0,
   music ~21 dB under voice; look at every strip.
10. **Deliver** the path (> 30 MB = desktop app only; say so) + what changed + anything not verified (music by ear).

## Hard rules (each cost a round on Ad 1)

- **Copy the reference's numbers, not its vibe.** Thin line too big and one-word line 2s made v1 feel "off" - measure.
- **No punctuation** on screen. Apostrophes and hyphens stay.
- **Line 2 = 2–3 words.** A single short word in line 2 blows up to 150 px and looks unbalanced.
- **Check disabled clips** in Premiere before deciding where b-roll is (two disabled V3 clips put b-roll captions on a face).
- **Whip only on a location change; leaks only on section changes; everything else hard cuts.**
- **Never put two `<video>` elements on the same footage at the same moment** (HyperFrames drops a frame: black half frame);
  build such effects as a pre-rendered clip (`whip.py`). CSS `-webkit-box-reflect` does not render on its videos.
- **GSAP `tl.set` times go 0.02 frame early** (`(f - 0.02) / FPS`) or a seek to the exact frame misses them (blank frame).
- **Captions sit on cuts** (edge within 7 f before / 4 f after snaps); a caption held later onto a cut appears without fade.
- **Shadow, not boxes.** Never dim or blur the b-roll behind text.
- **Timing is word-exact; QC before sending.** Frame count, audio and length of the render = the Premiere export.
- Ask before deleting anything that is not your own temp file.

## Files

| File | What |
|---|---|
| `scripts/build.py` | project.json + words + groups → `hf/index.html`, `hf/compositions/captions.html`, pieces.json, qc.json (`QC=1`: captions only) |
| `scripts/qc.py` | captions-only render vs export: on/off frames, line-2 frames, late words, still sheet |
| `scripts/final_qc.py` | final render: frames, black, whip side bands, audio offset, music level, loudness, transition strips |
| `scripts/whip.py`, `make_leak.py` | pre-built whip-pan clip(s); light-leak clip from the editor's pack (prints brightness per frame) |
| `scripts/music_bed.py`, `music_an.py`, `music_rank.py` | ducked music bed; reference/render music level, tempo, key; candidate ranking |
| `scripts/ref_study.py` | reference study: sheets, caption band, every-frame windows, cuts, line metrics, caption timing, font matcher |
| `scripts/zoom_an.py` | per-frame zoom of a video (reference camera moves; which b-roll shots are still) |
| `scripts/transcribe.py`, `pr.py`, `premiere_info.jsx`, `premiere_export.jsx` | transcript, Premiere bridge, sequence dump (with disabled clips), export |
| `assets/fonts/` | Montserrat Light + ExtraBold (OFL) |
| `assets/follow_card/` | Instagram follow card sub-composition + 5280 profile picture + the original standalone HyperFrames project |
| `examples/5280-ad1/` | the delivered job: project.json, groups.txt, words.json, pieces.json, generated HTML |
