---
name: kodlab-reel
description: Make a finished vertical Instagram Reel (1080x1920 MP4 + caption) for a business, in four stages - understand the business, write and score the script, voice it with ElevenLabs, build and render a word-timed animated video with music and SFX. Use when the user asks for a reel, reels, short video or ad video for Kodlab or a client ("reels yasab ber", "video qil", "shu biznes uchun reels"). Uzbek-first.
---

# kodlab-reel

One idea in, one postable Reel out: `out/<name>.mp4`, a poster, a caption, and the
script. Built from four parts that already proved themselves in this workspace, all
bundled here, so nothing else needs installing beyond Python, Playwright and ffmpeg:

| Stage | Part | Source |
|---|---|---|
| 1. Business | business context per brand | `product-marketing` (coreyhaines31/marketingskills, MIT), vendored in `vendor/product-marketing/` |
| 2. Script | hooks, scoring, beat timing | `ig-reel` tools (Jakeschincariol/instagram-agent-skill, MIT), vendored in `vendor/ig-reel/` |
| 3. Voice | ElevenLabs per-line TTS, word timings | `gen_voice.py` (faceless shorts creator by Hasan Aboul Hasan, MIT), vendored in `vendor/faceless-shorts/` |
| 4. Video | HTML composition, music bed, SFX, render | this skill's `scripts/` + music and SFX in `assets/` (from latent-spaces/brag) |

`<skill-dir>` below is the folder holding this file. Read each stage file when you
reach it, not before.

## Before anything

0. **This PC.** Read `<skill-dir>/local.md` (gitignored; made from
   `local.example.md`): where projects go, which `.env` holds the ElevenLabs key,
   and where the channel's voice profile is. Missing: ask, then write it.
1. **Which brand?** The business being advertised (Kodlab itself, Prava Maktab, a
   client). Its context lives in `<skill-dir>/brands/<slug>/business.md`
   (gitignored: brand files never leave this PC).
   No file yet: stage 1 makes it.
2. **Whose channel?** Read the channel's voice profile (path in `local.md`): the voice,
   the off-limits list and the proof that may be used. The brand file says what is
   sold; voice.md says who is speaking and what must never be said.
3. **The one idea.** One reel, one idea. If the request holds two, say so and pick one.

## Stage 1: Understand the business

Read `stages/1-business.md`. Gate: `business.md` exists for the brand, and its
pain, cost, customer words, proof and off-limits sections are filled or marked
blank. Never fill a blank with a guess.

## Stage 2: Script

Read `stages/2-script.md`. Gate: a hook that scores 70+ (on the English gloss),
`beats.py` clean, every number traced to `business.md` or labelled as an example
calculation, and the user has seen the script.

## Stage 3: Voice

Read `stages/3-voice.md`. Gate: `voice/voice/voice.wav` exists and `beats.json`
carries real word timings. Costs ElevenLabs credits: say roughly how many
characters before the first paid call.

## Stage 4: Video

Read `stages/4-video.md`. Gate: `out/<name>.mp4` passes `encode.py`'s checks
(frame count, duration, about -14 LUFS, poster as frame 0), the contact sheet has
been looked at, and the caption passes `vendor/ig-reel/caption.py`.

## Start a project

```bash
python -I <skill-dir>/scripts/new.py <projects>/reel-<name> --brand <slug>
```

Makes `script/`, `voice/`, `work/composition/index.html` (from the template),
`work/assets/` (fonts, brand logo if the brand folder has one) and `out/`.

## Rules that hold in every stage

- **Never invent proof.** No made-up clients, numbers, results or reviews. Example
  maths is fine when the screen and the caption say "misol".
- **Off-limits wins.** voice.md's off-limits list and the brand file's beat any idea.
- **Never publish.** The user posts. Never send, post or upload anything.
- **Secrets stay unread.** The ElevenLabs key lives in the `.env` file named in
  `local.md` (see stage 3). Check presence or prefix only; never print, read aloud,
  copy or type a key.
- **Ask one question at a time.**
- **Tools are English-tuned.** `hookscore.py`, `beats.py`, `humanize.py`/`detect.py` and the caption
  linter score English. Score an English gloss for structure, and treat Uzbek
  results as approximate.
- **ffmpeg** is not on the Bash PATH on this PC; the scripts find it in
  `%LOCALAPPDATA%\Microsoft\WinGet\Links`.

## Deliver

Send the MP4 to the user as a file, then in Uzbek: a scene table (time, screen, voice),
the hook score, the checks, the caption in a fenced block, and the files in `out/`.

## Reference

- `examples/excel-reel/`: a finished reel (script, beats.json with word timings,
  composition, caption). Read its composition before writing a new one.
- `brands/_example/business.md`: the empty brand template.
- `CREDITS.md`: where each part comes from, licences, music credit line.
