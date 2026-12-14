# Stage 3: Voice

Uses `<skill-dir>/vendor/faceless-shorts/gen_voice.py` (faceless shorts creator by Hasan
Aboul Hasan, MIT; small path changes listed in its `SOURCE.txt`). It voices each line separately with ElevenLabs, caches clips, fits each line
into its window and writes real word timings back into `beats.json`.

**Costs credits.** Before the first paid call, tell the user about how many
characters will be billed (the sum of the `tts` fields). The free ElevenLabs plan
is not for commercial use: if this reel is a paid ad, remind them once to check
their plan.

**The key:** `ELEVENLABS_API_KEY` is looked up in the environment, then in the file
named by `KODLAB_REEL_ENV`, then `<skill-dir>/.env`, then `~/.kodlab-reel/.env`.
`local.md` names the file that holds it; pass it as `KODLAB_REEL_ENV=<that file>`.
Never read, print, copy or type the key. To check it exists:
`grep -c '^ELEVENLABS_API_KEY=sk' <that file>` (prints a count only).

## Step 1: beats.json

`voice/beats.json` in the project:

```json
{
  "title": "<name> - voiceover",
  "format": {"width": 1080, "height": 1920, "fps": 30, "durationSec": 25.0},
  "vo": [
    {"start": 0.15, "text": "Kuniga bir soat Excel sizga yiliga 9 million turadi.",
     "tts": "Kuniga bir soat Eksel sizga yiliga to'qqiz million turadi."}
  ]
}
```

`text` is what the screen shows; `tts` is what is spoken (numbers spelled out).

## Step 2: Measure pass

Give each line a generous first window from the syllable count (4.6 a second), then:

```bash
KODLAB_REEL_ENV=<env file from local.md> \
  python -I <skill-dir>/vendor/faceless-shorts/gen_voice.py --beats <project>/voice/beats.json --model eleven_v4
```

Default voice is Liam (`TX3LPaxmHKxFdv7VOQHJ`), chosen by the user for Uzbek.
Listen-free check: read the printed table (raw duration, tempo, fit) for each line.

## Step 3: Snap the starts to the music grid

The music bed is 114.84 BPM, so one beat is `B = 60/114.84 = 0.52247 s`. Move each
line's `start` to a whole or half beat (`n * B`) after the previous line ends, keep
line 1 at 0.15, and set `durationSec` to the last line's end plus about 0.7 s.
Re-run the same command: unchanged `tts` text is served from cache, nothing is
re-billed, and the clips are re-fitted to the new windows (tempo capped at 1.3).

**Cache trap:** the cache key is `line-<index>-<hash>`. If you insert or delete a
line, the indexes shift and every later line would be billed again. Copy the
cached `line-XX-<hash>.mp3` and its `.words.json` to the new index first.

## Step 4: Result

- `voice/voice/voice.wav`: the full-length voice track
- `voice/beats.json`: each line now has `end` and `words` (absolute seconds)

Write the word times into the composition as a `W` table (see the example), and use
them to time every on-screen change. Tempo over 1.15 on a line means the line is
too long for its window: shorten the text or widen the window rather than speed it up.
