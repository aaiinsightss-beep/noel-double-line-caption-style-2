# Caption DNA: the measurements and how they were taken

References: `Ad 2 v3.mp4` (62.3 s, contractor speaking to camera + b-roll) and `Client Testimonials v1.mp4` (78.4 s, couple
on a porch), in `E:\Diksha Podcast\Episode 3 Tushar\Raw\`. Both 1080x1920 23.976, same caption style. Numbers at 1080x1920.
Where the editor's notes changed a value, the note wins and is marked **(editor)**.

| Property | Value | How |
|---|---|---|
| Font | Montserrat caps | letter shapes (M, W, G); matched by rendering candidates |
| Bold weight | ExtraBold 800 | stem 19 px at cap 70 (`ref_study.py fonts`) |
| Thin weight | Light 300 | stem 4.5 px at cap 70 |
| Thin size | 100 px (cap 70 px) | thin line cap rows 1117-1186 on every frame |
| Bold fit width | 755 px | THE CHEAPEST, BECAUSE, DIFFERENT, EVER MAKE, THAT YOU TRUST: all 750-762 px wide |
| Bold floor | ~82 px | long lines (MOST HOMEOWNERS 977 px) stay ~80-90 px instead of shrinking to 755 |
| Bold ceiling | **150 px** alone and as line 2 **(editor)** | the reference's biggest single word BECAUSE has a ~100 px cap (≈ 143-155 px); bigger looked "humongous" |
| Long thin line | shrinks to 755 px | CONTRACTOR STARTS, AND END UP WITH: thin 750-760 px wide |
| Tracking | bold −0.03em, thin −0.05em | measured width vs natural width |
| Line 1 position | cap middle y 1151, **on every shot, b-roll included (editor)** | constant in the reference on A-roll and b-roll |
| Line 2 position | cap top 28 px under line 1's baseline | cap top 1214 under a baseline at 1186, whatever line 2's size |
| State logic | line 1 bold alone → becomes thin when line 2 lands bold under it | every-frame sheets |
| Fade | 3 frames ~35 / 70 / 100 %; line 2 one frame behind | every-frame sheets |
| Timing | full opacity on the word, never before | reference median −0.0007 s vs word onsets; ours uses forced-aligned onsets |
| Blocks | a new block starts with each new shot | every cut in the reference starts a new caption |
| Shadow | dark, soft, down(-right), ~20 px tail; no box | pixel column under the T of THE CHEAPEST |
| Punctuation | none; apostrophes and hyphens stay **(editor)** | |
| Bottom shade | soft black gradient under the captions **(editor's Premiere recipe)** | Black Video at y 1375, rectangle mask feather 1000 |

## How to measure a new reference (≈ 15 min)
```
python ref_study.py sheet  ref.mp4 sheet.jpg            # what is A-roll / b-roll, where text sits
python ref_study.py band   ref.mp4 band.jpg             # every caption state at 2 fps: widths by eye
python ref_study.py dense  ref.mp4 dense.jpg 13.6 2.0   # every frame: how a caption enters, switches, leaves
python ref_study.py lines  ref.mp4 0.5,12.3,40.3        # cap rows/heights/x-spans of the white text at those times
python ref_study.py fonts  "THE CHEAPEST" 70 755 19     # weight + tracking from cap height, width, stem
python transcribe.py ref.mp4 reftx && python ref_study.py timing ref.mp4 reftx/words.json   # caption lead/lag
python ref_study.py cuts   ref.mp4 cuts                 # every transition, 4 before / 5 after
```
Then put a reference frame and ours side by side at the same moments before sending anything.
