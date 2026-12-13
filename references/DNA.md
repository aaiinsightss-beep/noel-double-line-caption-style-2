# Caption DNA: the measurements and how they were taken

> **Superseded where it differs by the Post 7 rules (SKILL.md, LESSONS.md):** no opening zoom, no whips, no b-roll push;
> A-roll zooms in and out (back to 1.0 before each cut); b-roll captions same size/place as A-roll, 150 px ceiling.


References: `Ad 2 v3.mp4` (62.3 s, contractor speaking to camera + b-roll) and `Client Testimonials v1.mp4` (78.4 s, couple
on a porch). Both 1080x1920 23.976. Same caption style. All numbers at 1080x1920.

## What was measured

| Property | Value | How |
|---|---|---|
| Font | Montserrat caps | letter shapes (M, W, G); matched by rendering candidates |
| Bold weight | ExtraBold 800 | stem 19 px at cap 70 (`ref_study.py fonts`: ExtraBold 16.8 at the same threshold, Black ~19 - ExtraBold chosen: overall weight/width matched; antialiasing eats ~2 px) |
| Thin weight | Light 300 | stem 4.5 px at cap 70 (Light 4.4, ExtraLight 2.5) |
| Thin size | 100 px (cap 70 px) | `ref_study.py lines`: thin line cap rows 1117-1186 on every frame |
| Bold fit width | 755 px | THE CHEAPEST, BECAUSE, DIFFERENT, THEY WERE TIMELY, THEM DONE IN, I'M CORA LEE, EVER MAKE, WORST PART: all 750-762 px wide |
| Bold floor | ~82-88 px | long lines (MOST HOMEOWNERS 977 px, SURROUNDING AREAS 970 px) stay ~80-90 px instead of shrinking to 755 |
| Bold ceiling | ~210 px alone, ~150 px as line 2 | BECAUSE ≈ 210; 6 DAYS and PROMISE™ cap ~104-105 px → ~150 px |
| Long thin line | shrinks to 755 px | CONTRACTOR STARTS, AND END UP WITH, THAT'S WHY WE STAND, MEANS TAKING CARE: thin 750-760 px wide |
| Tracking | bold −0.03em, thin −0.05em | measured width vs natural width (EVEN WHEN 587 vs 625 → −0.047; NO ONE'S LOOKING → −0.033) |
| Line 1 position | cap middle y 1151 | constant for single bold, thin, big words (BECAUSE centre ≈ 1152) |
| Line 2 position | cap top 28 px under line 1's baseline | cap top 1214 under a baseline at 1186, whatever line 2's size |
| B-roll position | same y in the reference | **editor's note for our job: centred on y 960 and 1.2x** |
| State logic | line 1 bold alone → becomes thin when line 2 lands bold under it | dense every-frame sheets (MY NAME IS / MICHAEL NASSO, THEM DONE IN / 6 DAYS, HE ASSURED US / HE COULD HAVE) |
| Fade | 3 frames ~35 / 70 / 100 %; line 2 one frame behind; one blank frame between captions | same sheets |
| Timing | full opacity right on the word | `ref_study.py timing` on Ad 2: 109 caption changes, median −0.0007 s vs word onsets |
| Shadow | dark, soft, down(-right), strong near the glyph, ~20 px tail; no box, no pool | pixel column under the T of THE CHEAPEST: 60 right under the letter on a 173 ground, back to 171 after ~20 px |
| Punctuation | Ad 2: none (apostrophes yes); Testimonial: has periods/commas | editor chose none |
| Music | soft minor underscore, no clear beat: Ad 2 75 BPM D minor bed −21.4 dB; Testimonial 86 BPM A minor bed −15.2 | `music_an.py` |
| Camera | see MOTION_AND_MUSIC.md | `zoom_an.py` |
| Transitions | see TRANSITIONS.md | `ref_study.py cuts` |

## How to measure a new reference (≈ 15 min)

```
python ref_study.py sheet  ref.mp4 sheet.jpg            # what is A-roll / b-roll, where text sits
python ref_study.py band   ref.mp4 band.jpg             # every caption state at 2 fps, 54 px grid: widths by eye
python ref_study.py dense  ref.mp4 dense.jpg 13.6 2.0   # every frame: how a caption enters, switches, leaves
python ref_study.py lines  ref.mp4 0.5,12.3,40.3        # cap rows/heights/x-spans of the white text at those times
python ref_study.py fonts  "THE CHEAPEST" 70 755 19     # weight + tracking from cap height, width, stem
python transcribe.py ref.mp4 reftx && python ref_study.py timing ref.mp4 reftx/words.json   # caption lead/lag
python ref_study.py cuts   ref.mp4 cuts                 # every transition, 4 before / 5 after
python zoom_an.py ref.mp4 2 > zoom.txt                  # camera moves
python music_an.py <folder with the refs>               # tempo, key, bed level
```
Then put a reference frame and ours side by side at the same moments (a 4-column sheet) before sending anything.
