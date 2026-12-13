---
name: noel-double-line-caption-style-2
description: "Noel Double Line Caption-Style 2: the 5280 / Noel caption look of the editor's '5280 Ad 2 v3' + 'Client Testimonials v1' references (Montserrat CAPS; a phrase lands alone in ExtraBold sized to 755 px (max 150 px), then turns Light when the next phrase lands bold under it; 3-frame 35/70/100 % fades; dark drop shadow; same size and place on A-roll AND b-roll), built in HyperFrames over a Premiere export. Word times are FORCED-ALIGNED (whisper runs early), every cut starts a new caption block, smooth visible zoom in/out on A-roll lines only (never b-roll, always back to 1.0 before a cut), golden light leaks covering topic-change cuts, a soft black bottom shade, a fresh music bed per video, and frame-exact QC incl. a per-frame zoom scan. Learned on 5280 'AD 1' (4 rounds) and 'Post 7 - Worth It or Save Your Money' (5 rounds, v5 approved 2026-12-13). Use when the editor (Tahjib) asks for 'Noel double line caption style 2', 'caption style 2', 'captions like Ad 2 / the client testimonial', or a 5280 / Noel ad, Q&A post or testimonial reel in that look."
---

# Noel Double Line Caption-Style 2

A finished vertical video in one pass: the editor's Premiere b-roll cut is exported, captioned in **HyperFrames** in the
measured two-state style, given smooth A-roll zooms, light leaks, a bottom shade and music, then QC'd frame by frame.
**The target is the approved Post 7 v5 on the first render.** Example: `examples/5280-post7/` (copy its project.json;
it rebuilds v5 pixel for pixel). Nothing from older versions is left in the code or the docs.

Read in this order before touching anything:
1. this file (the look, the workflow, the hard rules);
2. `references/LESSONS.md`: **every mistake that cost a review round, and the rule now**;
3. `references/ONE_SHOT.md`: the checklist that makes v1 the final;
4. `references/CODE.md`: how `build.py` works and every project.json key;
5. `references/DNA.md` (measurements), `QC.md` (what each check means).

**Order of authority:** the editor's notes for this video → this file → `references/*.md`.

## The five mistakes that cost the most rounds (all now enforced by build.py)

1. **Captions early, worst in pauses (Post 7 "MUST FIX").** Whisper word onsets run 0.2-0.6 s early. Always
   `python <S>/align.py base.mp4 cut/words.json cut/words_fa.json` (wav2vec2 forced alignment; every editor timestamp
   matched it to ±0.07 s). build.py refuses non-aligned words. Lines are fully on within 1 frame of their word, never before.
2. **Huge b-roll captions.** No centred/1.2x b-roll layout: captions keep the **same size and place on the whole video**.
   No phrase bigger than the reference's BECAUSE (**150 px** ceiling).
3. **Blocks running over a cut.** **Every cut starts a new caption block**; never the next shot's first words as line 2 of
   the previous block. build.py stops and lists any block that crosses a cut.
4. **Captions vanishing a frame before the cut.** A caption runs up to the cut when the next one starts there.
5. **Zoom flashes / zooms on b-roll.** Zoom in and out **on A-roll lines only**, smooth and visible (12-18 %), and back at
   1.0 before every cut. The A-roll after a b-roll shot always starts at normal framing (v2's "normal one frame, zoomed the
   next" after b-roll). **No zoom, push or pull on b-roll. No zoom that starts or snaps at a cut.** build.py asserts it
   (every zoom continues from the last scale, from 1.0 after a cut); `zoomscan.py` proves it on the render.

## The look

![anatomy](docs/img/anatomy.jpg)

| | A-roll and b-roll (same) |
|---|---|
| Font | Montserrat **CAPS**, white. Bold = **ExtraBold 800**, tracking **−0.03em**. Thin = **Light 300**, tracking **−0.05em** |
| State 1 (first phrase spoken) | line 1 alone in **ExtraBold**, sized so it is **755 px wide**, floor 82 px (then max 980 px wide), ceiling **150 px** |
| State 2 (next phrase spoken) | line 1 **switches to Light 100 px** (or 755 px wide if longer) **on the same centre**; line 2 lands **ExtraBold**, same 755 fit, ceiling **150 px**, cap top **28 px under line 1's baseline** |
| Place | x centred; **line-1 cap middle y 1151** (chest, under the shirt logo) on every shot, b-roll included |
| Motion | each state fades in over 3 frames **35 → 70 → 100 %**, line 2 one frame behind; nothing slides, scales or blurs |
| Timing | forced-aligned words; line 1: 35 % at word−1, 70 % on the word, 100 % at +1 (`lead` 1); line 2 the same (`lead2` 2, it is one frame behind) |
| Ends | a caption clears 1 blank frame before the next one, **except at a cut: it runs up to the cut**; never held past a cut |
| Shadow | 3 stacked `text-shadow`s in em (tight edge + 0.07em drop + 0.12em soft); firmer set when luma behind the text > 125. **No box** |
| Bottom shade | soft eased black gradient from y 740 (0) → 1180 (.28) → 1320 (.41) → 1920 (.65), under the captions, never zoomed (the editor's Premiere "Black Video + feathered mask") |
| Text | **no punctuation**; apostrophes and hyphens stay (YOU'VE, BUILT-INS) |

**Grouping** (`groups.txt`, `line 1 | line 2`):
- **Start a new block on every cut** (V1 jump cuts, b-roll in/out, b-roll→b-roll). List the cuts against the aligned words
  first (see ONE_SHOT.md) and group inside each shot.
- line 1 = 2-4 words that start the clause (≤ ~16 characters); line 2 = the **2-3 word continuation**
  ("OR YOU'VE HAD | BAD LIGHTING BEFORE"). One-word line 2 only as a punch or a long word ("COMFORTABLE").
- About 1 block in 4 is line 1 only: a short clause or one strong word ("SOUNDPROOFING", "NO BRAINER", "UNDERSTAND").
- Every size ≥ ~80 px (read `pieces.json`).

## Motion, transitions, shade, music

- **No opening zoom, no whip-pans, no b-roll push** (build.py refuses them). Hard cuts are the editor's own; b-roll to
  b-roll cuts stay clean (no leak, no zoom, no transition).
- **A-roll zooms** (`"zooms": "auto"`, the default): for each A-roll stretch between b-roll shots, an eased zoom in
  (power2.inOut, 0.8 s, to 1.15; 0.6 s to 1.12 on stretches < 2.5 s) starting on a caption, held, then eased out to 1.0
  ending 2 frames before the next cut. Stretches ≥ 6 s get two cycles; < 1.6 s none; the last shot of the video gets a
  gentle push to 1.08. Jump cuts inside a stretch are fine (scale is continuous). Read `zooms.json` and move a zoom onto a
  stronger line if needed (hand list = same keys). Camera times are frame-snapped 0.02 f early (`ft()`).
- **Light leaks** (editor: "good job"): golden burn from the editor's 4K pack, 165 %, screen blend, **fully covering frame
  ON the cut** (`peak` 8), clears in 3 frames. On **topic / section changes** only, ideally over the A-roll jump cut that
  starts the new topic (Post 7: 18.602 lighting, 31.740 soundproofing, 38.705 gym, 53.804 built-ins). Never between two
  b-roll shots (build.py refuses it).
- **Follow card** (`assets/follow_card/`) only if the CTA says "follow us".
- **Music:** **never reuse another video's track** - use the one the editor names, else ask / pick a new one. Bed ~21 dB
  under the voice (`final_qc.py` prints it); a dense beat needs ~−26 dB (`bed_db`), a soft underscore ~−18.5 dB.

## One-shot workflow

Project folder in the client folder, no `[` `]` in the path, e.g. `D:\Noel 5280 New\_captions_<name>\`. `<S>` = `scripts/`.

1. **Premiere:** `python <S>/pr.py <S>/premiere_info.jsx 30` reads the ACTIVE sequence - if it is not the one named, run a
   copy that finds the sequence by name (`app.project.sequences[k].name`). Every **[OFF]** clip is left out of
   `broll_clips`. If the editor gives an mp4 export, copy it to `base.mp4` and check duration = sequence end.
2. **Transcript:** `python <S>/transcribe.py base.mp4 cut` → read every word, note misheard ones for `fixes`
   ("Web bar" → "Wet bar"); then **`python <S>/align.py base.mp4 cut/words.json cut/words_fa.json`** (always).
3. **project.json** from `examples/5280-post7/project.json`: duration, frames, `broll_clips` (enabled only), `aroll_cuts`
   (V1 edges), `fixes`, `leaks`, `music` (this video's own track), `"zooms": "auto"` (the example holds v5's hand list).
4. **groups.txt**: print words with cuts interleaved (ONE_SHOT.md), group inside each shot. `build.py` asserts every word
   is used once in order and **stops on a block over a cut**.
5. **Build:** copy the `hf/` skeleton (hyperframes.json, package.json, meta.json) + `base.mp4` → `hf/assets/`;
   `python <S>/make_leak.py .`, `python <S>/music_bed.py .`, `python <S>/build.py .`; in `hf/`: `npx hyperframes check`.
6. **Captions QC:** `QC=1 python <S>/build.py .` → render → `python <S>/qc.py . out/qc.mp4 out/qc_sheet.jpg`: no early/late
   words (a "line 2 early" right after a big single word is a known false positive - look at the sheet); LOOK at the sheet.
7. **Full render:** `python <S>/build.py .`; `npx hyperframes render -o ../out/<name> v1.mp4` (~2-3 min per minute).
8. **Final QC:** `python <S>/final_qc.py . out/<name>.mp4` (frames = export, 0 black, audio offset 0, music ~21 dB under)
   **and `python <S>/zoomscan.py . out/<name>.mp4`** (no 1-frame flashes, no zoomed b-roll frame). Look at the leak strips:
   the cut frame must be fully covered.
9. **Deliver** to the client's Final folder (the very final goes in `Final\Final`), say what changed and what was not
   verified (music by ear). Files > 30 MB open in the desktop app only.

## Hard rules

- **Forced-aligned words only.** Never caption from raw whisper times.
- **Same caption size/place on A-roll and b-roll.** Never centre or enlarge b-roll captions.
- **New block on every cut; caption runs to the cut; never held past it.**
- **Zooms on A-roll lines only, smooth, visible, back at 1.0 before each cut. Nothing on b-roll. No fast punches.**
- **Leak's fully covering frame on the cut. Leaks on topic changes only, on cuts that touch the A-roll.**
- **No punctuation** on screen. Apostrophes and hyphens stay.
- **Music: a new track per video.**
- **Never put two `<video>` elements on the same footage at the same moment** (HyperFrames drops a frame).
- **GSAP `tl.set` / tween times go 0.02 frame early** (`(f - 0.02) / FPS`) or a seek to the exact frame misses them.
- **Check disabled clips** in Premiere before deciding where b-roll is.
- **QC before sending:** qc.py, final_qc.py, zoomscan.py, and look at the sheets.
- Ask before deleting anything that is not your own temp file.

## Files

| File | What |
|---|---|
| `scripts/build.py` | project.json + aligned words + groups → `hf/index.html`, `hf/compositions/captions.html`, pieces.json, qc.json, zooms.json; enforces the rules above |
| `scripts/align.py` | forced alignment (torchaudio wav2vec2 960h, CPU, model cached in torch hub) → `cut/words_fa.json` |
| `scripts/zoomscan.py` | per-frame zoom of the render vs the export: 1-frame flashes, zoomed b-roll frames |
| `scripts/qc.py` | captions-only render vs export: on/off frames, line-2 frames, late/early words, still sheet |
| `scripts/final_qc.py` | final render: frames, black, audio offset, music level, loudness, leak strips |
| `scripts/make_leak.py`, `music_bed.py` | light-leak clip from the editor's pack; ducked music bed |
| `scripts/transcribe.py`, `pr.py`, `premiere_info.jsx`, `premiere_export.jsx` | transcript, Premiere bridge, sequence dump, export |
| `scripts/shots.py` | the aligned words shot by shot (write groups.txt from it) |
| `scripts/ref_study.py` | measuring a NEW reference (DNA.md) |
| `assets/fonts/`, `assets/follow_card/` | Montserrat Light + ExtraBold (OFL); Instagram follow card |
| `examples/5280-post7/` | **the approved v5 job**: project.json, groups.txt, words(+_fa), zooms.json, generated HTML (rebuilds v5 exactly) |
