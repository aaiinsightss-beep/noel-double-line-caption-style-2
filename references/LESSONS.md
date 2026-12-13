# Lessons: every mistake that cost a review round, and the rule now

Learned on 5280 "AD 1" (2026-12-12) and "Post 7 - Worth It or Save Your Money" (2026-12-13, 5 rounds, v5 approved:
"that's the final one"). Only the current rule is written here; the old behaviour is gone from the code.

## Captions
| Mistake | Rule now (enforced) |
|---|---|
| Captions 0.2-0.6 s before the words, worst after pauses ("SERIOUS issue"). Whisper word onsets run early. | `align.py` forced alignment → `cut/words_fa.json`; build.py reads nothing else. Line fully on within 1 frame of its word, never before. Editor timestamps matched the aligned onsets to ±0.07 s. |
| B-roll captions centred and 1.2x ("huge, humongous"). | Same size and place on every shot; 150 px ceiling. |
| A new shot's first words shown as line 2 of the previous block ("having the option" after a cut). | Every cut starts a new block; build exits on a block over a cut. `shots.py` lists the words per shot. |
| Caption gone one frame before the cut ("looks so abrupt"). | A caption runs up to the cut when the next one starts there. |
| Caption held past a cut onto the next shot. | A caption ends at the first cut after its last word. |
| One-word line 2 blown up; line 1 too long and tiny. | line 2 = 2-3 word continuation; line 1 ≤ ~16 characters; sizes ≥ ~80 px. |
| Punctuation on screen. | Stripped; apostrophes and hyphens stay. |
| Disabled Premiere clips treated as b-roll. | `premiere_info.jsx` prints [OFF]; leave them out of `broll_clips`. |
| `premiere_info.jsx` read the wrong (active) sequence. | Check the sequence name; find the right one by name. |
| Blank frame on a state switch. | Every GSAP set 0.02 frame early. |

## Camera
| Mistake | Rule now (enforced) |
|---|---|
| Fast punch-ins / punch-outs on cuts (Post 8: "really horrible"). | No zoom changes on a cut. |
| No zoom at all (v1), then 3-5 % drifts nobody could see (v3: "why didn't you add zooms"). | Visible smooth zooms: 12-18 % in over 0.6-0.8 s power2.inOut on an A-roll line, hold, out to 1.0 before the cut (`zooms: auto`). |
| A-roll right after b-roll showed one frame normal, then zoomed (v2, "I told you the same thing"). The tween started on the cut frame and the seek missed it. | Every run starts at 1.0; each zoom continues from the last scale; camera times frame-snapped 0.02 f early; `zoomscan.py` must show no 1-frame flash. |
| Push-ins on b-roll ("do not add any zoom or push-ins on the b-roll shots"). | No zoom, push or pull on b-roll; build refuses it. |
| Opening blur zoom, whip-pans. | Not part of this style; build refuses them. |

## Transitions, look, sound
| Mistake | Rule now (enforced where possible) |
|---|---|
| Light leak's dim frame on the cut: the jump cut showed through. | The fully covering frame (8 of 12) sits on the cut. Look at `final_leak*.jpg`: +0 white. |
| Leaks / transitions between two b-roll shots (Post 8: "WHY did you add transition in between brolls"). | Leaks only on cuts that touch the A-roll, on topic changes; build refuses b-roll → b-roll leaks. |
| Captions hard to read on bright footage. | Firmer glyph shadow on bright b-roll + the bottom shade on every shot. |
| Same music as the previous video ("WTF MAN"). | A new track per video; the editor's pick when he names one; ~21 dB under the voice. |

## Process
- Read this file and SKILL.md before building; the editor repeats a note when a mistake comes back.
- Prove each rule on the render (qc.py, final_qc.py, zoomscan.py, the sheets and leak strips) before sending.
- Reviews arrive as `REVIEW.md` (E:\Frame io for vibemotion\reviews\...): frames are 0-based; "he says X here" = the real
  onset of X, a free check of the alignment.
- The very final goes into the client's `Final\Final` folder.
