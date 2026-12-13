# Transitions (from `ref_study.py cuts` on Ad 2: 23 cut events)

> **Superseded where it differs by the Post 7 rules (SKILL.md, LESSONS.md):** no opening zoom, no whips, no b-roll push;
> A-roll zooms in and out (back to 1.0 before each cut); b-roll captions same size/place as A-roll, 150 px ceiling.


| Ref time | Cut | What happens | Length |
|---|---|---|---|
| most cuts (5.09, 8.05, 10.05, 33.16, 34.99, 36.49, 37.87, 40.5, 41.96, 43.38, 45.42 ...) | b-roll ↔ b-roll, A ↔ b | **hard cut**; the new caption starts on the cut frame with its 35 % fade | 0 |
| 4.21-4.46 | A-roll outdoor (garage) → A-roll indoor (kitchen), before "BECAUSE" | **whip-pan**: old shot smears and pans left ~half a frame (4.21 slight, 4.25 heavy, 4.30 all smear); new shot comes in from the right with a **mirrored copy** beside it (4.34, 4.38 two copies of him), settles at 4.46. Caption stays sharp; old caption until the cut, new one fades in 1-2 f after | 4 + 5 f |
| 26.15-26.40 | A-roll TV room → A-roll kitchen ("AND THE WORST PART") | same whip-pan (doubled image, horizontal) | 4 + 5 f |
| 11.30-11.64 | b-roll → A-roll (section change) | **golden light leak**: warm burn grows over 3 f, white on the cut, clears in 3 f; burns over the caption too | ~8 f |
| 30.86-31.24 | A-roll → b-roll ("AFTER 25 YEARS", section change) | same light leak | ~9 f |
| 20.15 | A → A jump cut | hard cut with a small scale change (punch) | 0 |

Testimonial: an opening zoom-out (~3x → 1 in 0.9 s, very blurred first frames, captions scaled with it) and one
transition at 30.1 s; otherwise static and hard cuts.

## Rules derived
- Hard cuts by default. Make them land on caption starts.
- **Light leak** = section change (problem → solution, story → b-roll, → CTA). 2-3 per minute. Brightest frame on the cut.
- **Whip-pan** = the location changes between two A-roll shots. Never on a same-location jump cut ("pointless blur slide").
- Same-location jump cut = plain cut, optionally a punch in/out of the framing.

## Our implementation
- Leak: `make_leak.py` cuts the editor's pack (`D:\Video Editing\LL\FREE Light Leak Transitions Pack - 4K (ULTRA HD) [b-jt77qrRoA].mp4`)
  at 9.88 s for 0.80 s, 165 % speed, 1080x1920 crop → 12 frames, brightness `[6,18,49,161,194,211,183,217,243,65,20,7]`;
  `"peak": 6` puts frame 6 on the cut (bright from cut−3, white at cut+2, clear by cut+3). `mix-blend-mode: screen`.
  Not the 4.96 s white→orange leak: red haze for 4 frames on the next shot.
- Whip: `whip.py`, per cut T: frames T−4..T−1 = old shot shifted −560·p², blur σ = 90·p² (p = k/4); frames T..T+4 = new
  shot shifted +560·(1−p)², σ = 90·(1−p)² (p = k/5); canvas = [mirror | frame | mirror] so the gap shows a mirrored copy;
  horizontal Gaussian blur only. Output `hf/assets/whip_<i>.mp4` (9 frames) laid over `#cam` from T−4.
- Do not build it live in HyperFrames: `-webkit-box-reflect` renders nothing, and extra `<video>` copies of the footage
  make the main `<video>` render black for a frame on the cut.
