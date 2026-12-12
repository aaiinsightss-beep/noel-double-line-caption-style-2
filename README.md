# Noel Double Line Caption-Style 2

A Claude Code skill: direct-response ad captions in the style of the editor's "5280 Ad 2" and "Client Testimonials"
references, built in [HyperFrames](https://hyperframes.heygen.com) over a Premiere Pro export, with the reference's camera
moves, light leaks, whip-pan, Instagram follow card, music bed and frame-exact QC.

![anatomy](docs/img/anatomy.jpg)

- **Captions:** Montserrat caps. A phrase lands alone in ExtraBold sized to 755 px wide; when the next phrase is spoken
  the first line turns Light on the same centre and the new one lands bold under it. 3-frame fades (35/70/100 %), dark
  drop shadow, no punctuation. B-roll captions centred and 1.2x.
- **Transitions:** hard cuts on caption starts; golden light leaks on section changes; a full-frame whip-pan with
  mirrored edges only when the location changes.
- **Camera:** opening 2.2x blur zoom-out, eased emphasis zooms on key A-roll lines, slow push-ins on still b-roll.
- **CTA:** the Instagram follow card (tap → Following) on "follow us".
- **Music:** slow minor underscore, ducked ~21 dB under the voice.

Learned on 5280 Basements "AD 1 - Direct Response Ad" (2026-12-12) over four review rounds; every fix is written up in
`references/LESSONS.md`. Start with `SKILL.md`.

## Install
Copy this folder to `~/.claude/skills/noel-double-line-caption-style-2/`.
Needs: Python 3.12 (opencv-python, numpy, pillow, scipy, faster-whisper), ffmpeg, Node 20+ (`npx hyperframes`), and for
the Premiere steps the Premiere MCP Bridge panel.

## Quick start
```
python scripts/build.py <project>          # project.json + cut/words.json + groups.txt -> <project>/hf/
python scripts/make_leak.py <project>; python scripts/whip.py <project>; python scripts/music_bed.py <project>
cd <project>/hf && npx hyperframes render -o ../out/<name>.mp4
python scripts/final_qc.py <project> <project>/out/<name>.mp4
```
`examples/5280-ad1/` is the delivered job (project.json, groups.txt, words, generated HTML).

Fonts: Montserrat (SIL Open Font License).
