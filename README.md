# Noel Double Line Caption-Style 2

A Claude Code skill: direct-response ad captions in the style of the editor's "5280 Ad 2" and "Client Testimonials"
references, built in [HyperFrames](https://hyperframes.heygen.com) over a Premiere Pro export, with the reference's camera
moves, light leaks, whip-pan, Instagram follow card, music bed and frame-exact QC.

![anatomy](docs/img/anatomy.jpg)

- **Captions:** Montserrat caps. A phrase lands alone in ExtraBold sized to 755 px wide (max 150 px); when the next phrase
  is spoken the first line turns Light on the same centre and the new one lands bold under it. 3-frame fades (35/70/100 %),
  dark drop shadow, no punctuation, **same size and place on A-roll and b-roll**.
- **Timing:** words forced-aligned to the audio (`align.py`); each line is fully on within one frame of its word. Every cut
  starts a new caption block; a caption runs up to the cut.
- **Camera:** smooth, visible zoom in and out on A-roll lines only (auto-planned), back to normal before every cut; b-roll
  plays exactly as cut.
- **Transitions:** the editor's hard cuts; golden light leaks covering the cut on topic changes.
- **Look:** soft black shade from the bottom so captions stay clear; music bed per video ~21 dB under the voice.
- **QC:** captions vs export frame by frame, final render checks, per-frame zoom scan (no 1-frame flashes).

Learned on 5280 Basements "AD 1" (4 rounds) and "Post 7 - Worth It or Save Your Money" (5 rounds, v5 approved
2026-12-13); every fix is in `references/LESSONS.md`. Start with `SKILL.md`.

## Install
Copy this folder to `~/.claude/skills/noel-double-line-caption-style-2/`.
Needs: Python 3.12 (opencv-python, numpy, pillow, scipy, faster-whisper, torch + torchaudio for align.py), ffmpeg, Node 20+ (`npx hyperframes`), and for
the Premiere steps the Premiere MCP Bridge panel.

## Quick start
```
python scripts/transcribe.py base.mp4 cut && python scripts/align.py base.mp4 cut/words.json cut/words_fa.json
python scripts/shots.py <project>           # words per shot -> write groups.txt (new block on every cut)
python scripts/make_leak.py <project>; python scripts/music_bed.py <project>; python scripts/build.py <project>
cd <project>/hf && npx hyperframes render -o ../out/<name>.mp4
python scripts/final_qc.py <project> <project>/out/<name>.mp4; python scripts/zoomscan.py <project> <project>/out/<name>.mp4
```
`examples/5280-post7/` is the approved job to copy (rebuilds v5 exactly); `examples/5280-ad1/` is the older Ad 1 look.

Fonts: Montserrat (SIL Open Font License).
