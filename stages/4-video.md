# Stage 4: Video

An HTML page draws every frame as a pure function of time; headless Chrome
screenshots it 30 times a second; ffmpeg mixes music, SFX and voice and encodes.
Read `../examples/excel-reel/composition.html` before writing a new composition.

## The composition contract

`work/composition/index.html` (scaffolded by `new.py` from the template) must:
- draw everything from `window.renderAt(t)`, a **pure function of t**: no timers,
  no CSS transitions or animations, no randomness except a seeded generator
- expose `window.META = {B, FPS, DUR, frames}`, `window.SFX = [{t, f, v}]` (cue
  time, file relative to the SFX folder, volume) and `window.setGuides(on)`
- be 1080x1920 and keep text inside the safe zone: y 250-1440, and the right 230 px
  clear from y 960 down. `setGuides(true)` paints the unsafe areas pink for stills.

Timing comes from the voice: copy word times from `voice/beats.json` into a `W`
table and key every reveal to a word (`W.tqqiz - 0.15`). Scene changes sit on the
music grid (`n * B`).

Patterns from the finished reels (all in the example):
- hook card up at frame 1, its payoff line pops on the key word
- scenes enter with a bottom-up wipe and an accent edge (`scene(id, t, a, b, true)`)
- numbers count up (`fmt(n * easeOut(p))`), formulas type out character by character
  with key-press SFX, results flash once
- a CTA scene: headline, logo on the brand word, button pressed with a ripple
- brand colours and font come from business.md's Visual section

## Step 1: Stills and the contact sheet

```bash
python -I <skill-dir>/scripts/render.py work/composition/index.html sheet work/sheet.png 0 1.5 3.9 ...
```

Pick one time per beat plus every pop. Look at the sheet: text in the pink zones,
overlaps, a frame-1 hook, numbers that match the voice. Fix and repeat. Use
`stills <dir> t...` instead of `sheet` to get full-size PNGs.

## Step 2: All frames

```bash
python -I <skill-dir>/scripts/render.py work/composition/index.html frames work/frames
```

Run it in the background (750 frames take a few minutes). It also writes
`work/sfx.json` and `work/meta.json` for the mix.

## Step 3: Mix

```bash
python -I <skill-dir>/scripts/mix.py --work work --voice voice/voice/voice.wav --music vol-9
```

Music: Sascha Ende "Happy Beats Business Moves" from `<skill-dir>/assets/music/`, 114.84 BPM.
`--music vol-9` (first beat at 1.07 s) or `vol-11` (1.60 s); the offset is applied
so beat 1 lands on t=0. The voice ducks the music (sidechain), and SFX step back
while someone talks. Writes `work/mix-voiced.wav`.

## Step 4: Encode, poster, checks

```bash
python -I <skill-dir>/scripts/encode.py --work work --out out/<name>.mp4 --poster 3.9
```

- `--poster`: the time of the best still frame (usually the settled hook). It is
  copied over frame 0, so the idle thumbnail everywhere is that frame, and it is
  saved as `out/poster.png` and `out/<name>.jpg`.
- Loudness is measured and gained to -14 LUFS with a -1 dBTP ceiling.
- It prints frame count, duration, LUFS and peak, and builds `work/check-final.png`
  from the encoded file. Look at it.

## Step 5: Caption

Write `out/caption.txt`, then lint it:
`python -I <skill-dir>/vendor/ig-reel/caption.py out/caption.txt --keywords "<2-3 search phrases>"`.
Job A: the reel carries the hook. Rules that apply here:
the first line is the ask, one ask, up to 5 hashtags, no links, search phrases from
business.md in the body, "misol" on any example numbers, and the music credit as
the last line:

```
Musiqa: Sascha Ende, "Happy Beats Business Moves Vol. 9" (ende.app), CC BY 4.0
```

The linter misses Uzbek asks ("Direktga yozing") and flags "no call to action":
that warning is false when the ask is there.

Also write `out/script-uz.txt` (spoken lines with start times, on-screen text,
the arithmetic, the hook score, the music credit).
