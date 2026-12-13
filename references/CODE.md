# How the code works (`scripts/build.py`)

Input: `project.json`, `cut/words.json` (`[{w,s,e}]`), `groups.txt`. Output: `hf/index.html` (main composition),
`hf/compositions/captions.html` (caption sub-composition), `pieces.json`, `qc.json`. Fonts, follow card files are copied
into `hf/` from `assets/` when missing.

## 1. Words → tokens
- `fixes` replace misheard spans (`{"from": ["cruise"], "to": ["crews,"]}`); a span of n spoken tokens is spread over m words.
- `"half -finished"` (whisper's split hyphen) is joined.
- `norm()` = lowercase letters/digits only, so punctuation never breaks a match.

## 2. groups.txt → groups
Each line `line 1 | line 2`; every word must match the next spoken token (assert prints the time if not); `-word` drops a
spoken filler. Every spoken word must be used exactly once.

## 3. Timing (frames, `fi(t) = round(t*FPS)`)
- `f0` = first word onset − `LEAD` (2 f), then `snap()`: if within 7 f before / 4 f after a cut, it moves onto the cut;
  moved later → `late = True` (appears at 100 %, no fade, so it is not later still).
- `f2` (line 2) = its first word − 2 f (at least f0 + 2).
- `f1` (end) = min(next caption's f0 − 1, last word end + 0.45 s), snapped onto a cut 1 f before / 7 f after if one is there.
  The −1 gives the reference's one blank frame between captions.
- If line 2 would show < 2 frames it is dropped (never flash).

## 4. Pieces
A group crossing an A-roll ↔ b-roll boundary is split at the cut (layout changes there, no re-fade). B-roll ↔ b-roll cuts
do not split. `is_b()` uses the enabled `broll_clips`.

## 5. Sizes (PIL measures the real glyphs + tracking)
```
bold_size(text, k, max) = 755k / width_at_1px  ; if < 82k: min(82k, 980/width_at_1px) ; min(max*k)
thin_size(text, k)      = min(100k, 755k / width_at_1px)
```
k = 1 on A-roll, 1.2 on b-roll; max 210 for state 1, 150 for line 2.

## 6. Layout
`line-height: 1` boxes; Montserrat baseline sits at 0.8585 em in the box (ascent 968 + descent 251 = 1.219 em, half
leading −0.1095), cap height 0.70 em. So:
- state-1 box top = y1 − (0.8585 − 0.35)·s1b (puts its cap middle on y1);
- state-2 thin box top = y1 − 0.5085·s1t; line-2 box top = y1 + 0.35·s1t + 28k − 0.1585·s2 (cap top 28k under the baseline).
- A-roll y1 = 1151. B-roll: two-line → y1 = 960 − (0.7·s1t + 28k + 0.7·s2)/2 + 0.35·s1t (finished block centred); one line → 960.
- `.ln` boxes span −200..1280 px so wide words never wrap (`white-space: nowrap`).

## 7. HTML per piece
```html
<div id="c12" class="clip cap bright" data-start="12.17880" data-duration="1.25125" data-track-index="0">
  <div class="ln b st1"  style="top:1066.0px;font-size:88.6px">DOING NOTHING</div>
  <div class="ln t st2"  style="top:1103.8px;font-size:92.9px">DOING NOTHING</div>
  <div class="ln b st2b" style="top:1193.6px;font-size:150.0px">FOR YOU</div>
</div>
```
All `.ln` start at opacity 0. The `clip` element's data-start/duration make HyperFrames show it only on its frames.

## 8. Fades (GSAP, stepped on exact frames)
```js
tl.set("#c12 .st1", {opacity: .35}, (a-0.02)/FPS); ... .7 at a+1, 1 at a+2        // state 1
tl.set("#c12 .st1", {opacity: 0}, (f2-0.02)/FPS);                                 // state switch
ramp(".st2", f2); ramp(".st2b", f2, 1)                                             // thin line + line 2 one frame later
```
The −0.02 frame matters: a set at exactly f/FPS was missed by HyperFrames' seek (blank frame). A piece that starts after
line 2 already landed sets `.st2/.st2b` to 1 at once; a continuation or held-to-cut piece sets `.st1` to 1 at once.

## 9. Shadow CSS (em, scales with size)
```css
.ln { text-shadow: 0 0 .03em rgba(0,0,0,.35), .02em .07em .07em rgba(0,0,0,.62), .03em .12em .22em rgba(0,0,0,.38); }
.t  { text-shadow: 0 0 .035em rgba(0,0,0,.55), .02em .06em .06em rgba(0,0,0,.65), .03em .12em .22em rgba(0,0,0,.4); }
.bright .b { ... .04em .5 / .07em .08em .75 / .13em .3em .5 }   .bright .t { ... .05em .7 / .06em .07em .8 / .13em .3em .55 }
```
`bright` = mean luma of y 820-1110, x 150-930 of the export, max over 3 frames of the piece, > 125.

## 10. index.html structure (z order)
```
#root
  #intro            (opening zoom + blur; contains camera AND captions so the caption rides the opening like the reference)
    #cam            (emphasis zooms, b-roll pushes; transform-origin 540 720)
      video#base    (the Premiere export, audio on)
    video.whip      (pre-built whip clip, z 1, 9 frames)
    #captions       (sub-composition, z 2 - never zoomed by #cam)
  video.leak        (screen blend, z 4, brightest frame on the cut)
  #follow           (follow card sub-composition, z 3)
  audio#music       (music_bed.wav)
```
Camera moves are `tl.fromTo("#cam", {scale}, {scale, duration, ease, immediateRender: false}, t)` from project.json
`zooms` (`{"t", "from", "to", "dur", "ease"}` or `{"t", "set"}`) and `push` (`[a, b, +1 push / -1 pull]`, 3 %/s).

## 11. QC=1
Same captions, no opening/zooms/pushes/whips/leaks/card, so `qc.py` can diff the render against the export pixel-for-pixel.

## 12. Post 7 rules (2026-12-13) - defaults now
| key | default | what |
|---|---|---|
| `words` | `cut/words_fa.json` | forced-aligned words (align.py); anything else exits unless `allow_whisper_times` |
| `lead` / `lead2` | 1 / 2 | frames the line-1 / line-2 fade starts before the word (line 2 also lags 1 f) |
| `snap_after` | 2 | a caption start up to 2 f after a cut moves onto the cut (7 f before still snaps later) |
| `max_state1` | 150 | size ceiling of a phrase alone |
| `broll_layout` | `aroll` | b-roll captions same size + y as A-roll (`centre` = Ad 1: centred on 960, x`scale_broll`) |
| `end_at_cut` | true | a caption never holds past the first cut after its last word |
| (always) | | gap before the next caption = 0 if it starts on a cut, else 1 blank frame |
| `allow_block_over_cut` | false | build exits listing any group with words on both sides of a cut |
| `zooms` | `auto` | `auto_zooms()`: per A-roll run zoom in on a caption (power2.inOut 0.8 s → 1.15, short runs 0.6 s → 1.12), hold, out to 1.0 ending 2 f before the cut; runs ≥ 6 s two cycles; last shot push 1.08. Written to `zooms.json` |
| `allow_broll_zoom` | false | otherwise: `push` forbidden, no zoom overlapping b-roll, each A-roll run back at 1.0 by its cut (asserted) |
| `leak.peak` | 8 | leak frame placed on the cut (8 = fully covering; 6 was a dip and the cut showed) |
| `shade` | Post 7 stops | `[[y, alpha], ...]` eased linear-gradient div over #cam, under #captions; `false` = off |
Camera times go through `ft(t) = (round(t*FPS) - 0.02) / FPS`.
