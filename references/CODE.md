# How the code works (`scripts/build.py`)

Input: `project.json`, `cut/words_fa.json` (forced-aligned `[{w,s,e}]`), `groups.txt`. Output: `hf/index.html`,
`hf/compositions/captions.html`, `pieces.json`, `qc.json`, `zooms.json`. Fonts and the follow card are copied into `hf/`.

## project.json keys (everything else is fixed in the code)
| key | what |
|---|---|
| `video`, `fps`, `duration`, `frames` | the export (`base.mp4`) |
| `y_aroll` | line-1 cap middle, default 1151 (chest under the shirt logo); used on EVERY shot |
| `broll_clips` | enabled b-roll shots `[a, b]` (no [OFF] clips) |
| `aroll_cuts` | V1 clip edges (jump cuts) |
| `fixes` | misheard words `{"from": [...], "to": [...]}` |
| `zooms` | `"auto"` (default) or a hand list `{"t", "from", "to", "dur", "ease"}` |
| `leaks` | cut times that start a new topic (A-roll cuts only) |
| `card` | `{"at", "dur"}` Instagram follow card, only on "follow us" |
| `music` | `{"track", "title", "bed_db", "duck_db"}` for music_bed.py - this video's own track |

`push`, `opening`, `whips` are refused (old moves the editor rejected).

## 1. Words → tokens
- `fixes` replace misheard spans; a span of n spoken tokens is spread over m words. `"built -ins"` is joined.
- `norm()` = lowercase letters/digits only, so punctuation never breaks a match.

## 2. groups.txt → groups
`line 1 | line 2` per line; every word must match the next spoken token; `-word` drops a spoken filler; every word is
used exactly once (assert prints the time if not).

## 3. Timing (frames, `fi(t) = round(t*FPS)`)
- `f0` = first word − 1 f (`LEAD`), then `snap()`: within 7 f before / 2 f after a cut it moves onto the cut; moved later
  → `late` (appears at 100 %, no fade).
- `f2` (line 2) = its first word − 2 f (`LEAD2`; line 2 also lags one frame, so it is 35 % at word−1, 100 % at +1).
- `f1` (end) = min(next caption's f0 − gap, last word end + 0.45 s, the first cut after the last word); gap = 0 when the
  next caption starts on a cut (it runs up to the cut), else 1 blank frame.
- If line 2 would show < 2 frames it is dropped.
- **Exit** if any group holds words on both sides of a cut (every cut starts a new block).

## 4. Pieces, sizes, layout
- A group is split into pieces where A-roll / b-roll changes (only the shadow strength differs; no re-fade).
- `bold_size = min(150, 755 / width_at_1px)` (floor 82, then max 980 px wide); `thin_size = min(100, 755 / width)`.
- Line-height-1 boxes; baseline at 0.8585 em, cap 0.70 em. State-1 top = y1 − 0.5085·s1b; thin top = y1 − 0.5085·s1t;
  line-2 top = y1 + 0.35·s1t + 28 − 0.1585·s2. y1 = `y_aroll` everywhere.
- `bright` = mean luma of y 1080-1370, x 150-930 of a b-roll piece > 125 → firmer glyph shadow.

## 5. Fades (GSAP, stepped on exact frames)
35 / 70 / 100 % on three frames; every `tl.set` at `(f - 0.02) / FPS` (a set on exactly f/FPS is missed by the seek).

## 6. Zooms
- `aroll_runs()` = A-roll stretches between b-roll shots (jump cuts inside are fine).
- `auto_zooms()`: per run, zoom in on a caption start (power2.inOut 0.8 s → 1.15; runs < 2.5 s: 0.6 s → 1.12), hold, zoom
  out to 1.0 ending 2 frames before the cut (0.5-0.85 s). Runs ≥ 6 s: two cycles split on a caption near the middle;
  < 1.6 s: none; the last shot of the video: gentle push 1.0 → 1.08.
- A `set 1` at every b-roll start. Checks (exit): no zoom overlaps b-roll; inside a run every zoom starts where the last
  ended, the first from 1.0; a run that ends on a cut is back at 1.0 by then.
- Camera times go through `ft(t) = (round(t*FPS) - 0.02) / FPS`.

## 7. Shade, leaks, card, music
- `#shade`: a static eased linear-gradient div (y 740 → 0, 1180 → .28, 1320 → .41, 1920 → .65), over `#cam`, under captions.
- Leaks: `leak_a.mp4` (make_leak.py), screen blend, frame 8 of 12 (fully covering) on the cut. Exit if a leak is not on a
  cut or sits between two b-roll shots.
- Card: `compositions/follow.html` sub-composition. Music: `assets/music_bed.wav` if present.

## 8. index.html (z order)
```
#root
  #cam       (zooms; transform-origin 540 720)
    video#base  (the export, audio on)
  #shade     (z 1)
  #captions  (sub-composition, z 2, never zoomed)
  #follow    (z 3)   video.leak (z 4, screen)   audio#music
```

## 9. QC=1
Captions only (no zooms, shade, leaks, card) so `qc.py` can diff the render against the export pixel for pixel.
