# Stage 2: Script

Uses the `ig-reel` tools vendored in `<skill-dir>/vendor/ig-reel/`: `hooks.json`
(26 formulas), `hookscore.py`, `beats.py`. Read `hooks.json` before writing hooks.

## Step 1: Pick the angle from business.md

Start from **Pain and its cost**. The strongest reels in this workspace turned a
pain into a number the viewer can check:
- Excel reel: "1 soat kuniga" → 264 soat → 9 mln so'm a year (example salary, labelled)
- Prava reel: "xato qilsangiz, sababini tushuntiradi" (the app's real feature)

One idea per reel. The payoff must come from **Proof** or **Differentiation**,
never from thin air.

## Step 2: Three hooks, scored

1. Write three hooks from three different formulas in `hooks.json`. Write each as
   the Uzbek spoken line, its on-screen card (6 words or fewer), and an English gloss.
2. Put the English glosses in `script/hooks-en.txt`, one per line, and run
   `python -I <skill-dir>/vendor/ig-reel/hookscore.py script/hooks-en.txt`.
3. Under 70: rewrite. What lifted weak hooks here was **stakes aimed at the viewer**
   ("sizga ... turadi", "costs you"). A neutral fact ("is nine million") scored
   about 40; the same fact as the viewer's loss scored 81.
4. Show the user the ranking in a few lines and say which one you shoot and why.

## Step 3: The script

Write `script/script.txt`, one spoken line per beat, 6 to 8 lines, 20 to 30 seconds:

```
Hook (0-4 s)       the claim with its number, aimed at the viewer
Stake / proof      the calculation or the moment that makes it real
Body (2-4 lines)   one step per line, the frame changes every line
Turn               what changes with the product
Ask + loop         the one action, echoing a word from the hook
```

Uzbek rules learned the hard way:
- **Pace:** ElevenLabs eleven_v4 with Liam speaks Uzbek at about **4.6 syllables a
  second**. Count syllables per line and give each line a window that fits.
- **Numbers and domains** are written normally in `text` but spelled out in `tts`:
  "9 million" → "to'qqiz million", "kodlab.uz" → "Kodlab nuqta uz", "Excel" → "Eksel".
- **No absolute claims you cannot prove.** Avoid "har bir", "eng yaxshi", "100%"
  unless business.md proves it.
- **Example maths:** say the assumption out loud or on screen ("oylik 6 million
  bo'lsa") and mark it "misol" on screen and in the caption. Check the arithmetic.
- **CTA:** the main ask from business.md (for Kodlab: bepul 20 daqiqalik konsultatsiya,
  kodlab.uz). No phone numbers or e-mails in the video.

## Step 4: Time it

Write the English gloss of the script to `script/script-en.txt` and run
`python -I <skill-dir>/vendor/ig-reel/beats.py script/script-en.txt --target 25`.
Fix real flags (a beat over 4 s, no loop). Its hook-length flag uses English pace;
check the real hook length after stage 3.

## Step 5: On-screen text

A separate list, with times: the hook card is up at frame 1, 6 words or fewer per
card, everything inside y 250-1440, right 230 px clear below y 960.

## Step 6: Humanize and show

Run the humanizer on the script (scores are approximate for Uzbek):
`python -I <skill-dir>/vendor/ig-reel/humanize.py script/script.txt --report`, then
`python -I <skill-dir>/vendor/ig-reel/detect.py script/script.txt`. Show the user the
script, the on-screen list and the hook score. Go on to stage 3 only after they
have seen it; a "ha"/"ok" or a mid-task go-ahead is enough.
