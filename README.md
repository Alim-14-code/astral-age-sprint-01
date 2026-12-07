# Astral Age Sprint: One Minute of Star Magic

[![Astral Age Sprint](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Alim-14-code/astral-age-sprint-01/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Alim-14-code/astral-age-sprint-01/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical video (1080x1920, H.264 + AAC) — the pilot for an 80s
New Age space magic fantasy series. A hooded traveller in a deep-violet
cloak, face in shadow, crosses a chrome desert under a ringed violet
nebula, wakes a chrome tetrahedron, crosses a bridge of light, raises a
glowing orb that rearranges the constellations, and steps through a chrome
monolith door into golden dawn — returning to the ridge where the journey
began, now lit from within.

Everything in it is original: the 8 shots were generated for this entry,
and the synth-pad soundtrack was synthesized with ffmpeg oscillators only —
no borrowed footage, art, music, logos, or characters, and no real people.

## Files

- `video.mp4` — the video (60 s, 1080x1920, H.264 + AAC)
- `keyframes.jpg` — the sheet of 8 stills, made from `video.mp4` with the
  exact commands in the competition kit
- `build_video.py` — the program that made the video (ffmpeg zoom/pan
  assembly + synthesized synth-pad audio)
- `main.py` — standard-library-only entry point: copies `keyframes.jpg` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` and prints that path

## Rebuild

```sh
python3 build_video.py
```

Frames live outside the repo (generated stills are intermediates, not
shipped); `build_video.py` reads them from the sibling scratch directory by
default (`--frames-dir` overrides).
