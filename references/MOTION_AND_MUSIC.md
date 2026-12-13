# Camera moves, follow card and music

> **Superseded where it differs by the Post 7 rules (SKILL.md, LESSONS.md):** no opening zoom, no whips, no b-roll push;
> A-roll zooms in and out (back to 1.0 before each cut); b-roll captions same size/place as A-roll, 150 px ceiling.


## Camera (from `zoom_an.py` on both references)
- **Testimonial opening:** scale ~3.3x → 1.0 in ~0.9 s, ratio per 2 frames 0.58, 0.76, 0.87, 0.92 ... = expo.out; first
  frames heavily blurred; captions scale with it. Ours: `#intro` 2.2x → 1 in 0.95 s expo.out, blur 18 px → 0 in 0.45 s,
  origin on the face (540, 700).
- **Ad 2 A-roll:** 16.85-17.8 s eased zoom-in 1.06 → 1.40 (ratios rise then fall = ease in-out, ~0.9 s), held; 20.27 eased
  zoom-out; 48.97 quick zoom-out 1.28 → 1.0 (0.5 s); 53.6 fast zoom-in into a cut; 61.0 zoom-out at the end. Captions are
  not zoomed. Ours: 1.0 → 1.22-1.28 in 0.9 s power2.inOut on one key line per A-roll stretch, held to the next cut, then a
  plain punch-out (`set 1`) or 0.55 s expo.out when the next shot starts punched in. Ad 1 picks: "it's just sitting there",
  "nobody wants to deal with", "half-finished room", "follow us here on Instagram"; last shot slow push 1 → 1.05 in 2.3 s.
- **Ad 2 b-roll:** slow linear pushes ~3 %/s (5.17-8.0 s: 1.0 → 1.085), sometimes a pull-out. Ours: `push` on shots whose own
  motion is < ~2.5 % (`zoom_an.py base.mp4 2`, product of per-step scales inside the shot); one pull-out every ~4 pushes.
  Never push shots that already move (gimbal, slider).

## Instagram follow card (`assets/follow_card/`)
Origin: the HyperFrames project made for 5280 Ad 2 (`E:\Noel chodna 3\Ad v2\follow_overlay`, also rendered there as
`5280 Instagram Follow Overlay.mov`, ProRes 4444 with alpha). White rounded card (920x196 at x 80, y 860), Instagram ring
around the 5280 logo, handle `5280basements_renovationsllc`, name "5280Basements & Renovations LLC", blue Follow button.
Timeline: card in 0.05-0.75 s (expo.out, from y+90, blur), finger at 1.0 s, tap 1.6 s, Follow → Following 1.68-2.1 s,
finger out 1.85 s, card out at **3.15 s** (was 3.7 in Ad 2; shortened so it leaves before the Ad 1 CTA cut). Duration 3.5 s.
Place `card.at` so the card is settled by "follow" and the tap lands on "Instagram" (Ad 1: at 45.75, "follow" 46.18,
"Instagram" 47.04). For another client: change the handle/name text and `follow_pfp.jpg` in `follow.html`.

## Music
References (`music_an.py`): Ad 2 75.5 BPM (beat confidence 0.09 = no real beat), D minor, bed −21.4 dB, mids-heavy
(piano/pad); Testimonial 86.5 BPM, A minor, bed −15.2 dB, more bass. → slow, minor-key, soft underscore, no drums.
Ad 1 pick: **Pixabay 618654** (folk / inspiring, A minor, 79 BPM, low hats) from the vetted list in
`D:\Noel 5280 New\_captions_wwa\music_cand\` (ranked with `music_rank.py`); backup **647427** (cinematic documentary,
F# minor, 60 BPM). Avoid upbeat/corporate (C major 100-118 BPM candidates) for this style.
`music_bed.py`: high-pass 40 Hz, −2 dB @300, −4 dB @2.8 kHz, −1.5 dB @5 kHz, bed −18.5 dB, −4 dB duck under speech
(attack 0.1 s, release 0.45 s, gaps < 0.4 s merged), 0.3 s fade in, 2 s fade out. Result: bed −21.8 dB (music_an),
music ~21 dB under the voice, −16.3 LUFS integrated, peak −4.3 dBFS. Check by ear if possible; say it was not if not.
