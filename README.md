# kodlab-reel

Biznes uchun tayyor vertikal Instagram Reels (1080x1920 MP4, muqova va caption) yasaydigan AI agent skill'i (Agent Skills formati, `SKILL.md`). Bitta g'oya kiritiladi, natijada joylashga tayyor video chiqadi.

*An AI agent skill (Agent Skills format) that turns one idea into a finished, voiced, animated Instagram Reel for a business. Uzbek-first.*

## To'rt bosqich

| # | Bosqich | Nima qiladi | Natija |
|---|---|---|---|
| 1 | Biznes | Biznesni o'rganadi: mijozning og'rig'i va uning narxi, mijoz so'zlari, isbot, taqiqlar | `brands/<slug>/business.md` |
| 2 | Ssenariy | 26 formuladan 3 ta hook yozadi, ularni baholaydi, beat'larni vaqtga soladi | `script/script.txt` |
| 3 | Ovoz | ElevenLabs bilan har bir qatorga ovoz beradi va so'zlarning aniq vaqtini oladi | `voice/voice/voice.wav`, `beats.json` |
| 4 | Video | HTML kompozitsiya, render, musiqa, SFX, -14 LUFS, muqova, tekshiruvlar | `out/<name>.mp4`, `out/caption.txt` |

Har bosqichning qoidalari `stages/` papkasida.

## Kerakli dasturlar

- Python 3.10+
- Playwright: `pip install playwright`, keyin `playwright install chromium`
- ffmpeg va ffprobe (PATH'da yoki WinGet orqali o'rnatilgan bo'lishi kerak)
- ElevenLabs API kaliti (faqat 3-bosqich uchun)

Qolgan hamma narsa repo ichida: skriptlar, musiqa, SFX, shriftlar.

## O'rnatish

Repo'ni AI agentingizning skills papkasiga ulang. Quyida `<skills>` o'rniga o'sha papkaning yo'lini yozing.

Windows (junction, admin huquqi kerak emas):

```powershell
New-Item -ItemType Junction -Path "<skills>\kodlab-reel" -Target "C:\path\to\kodlab-reel"
```

macOS / Linux:

```bash
ln -s /path/to/kodlab-reel <skills>/kodlab-reel
```

ElevenLabs kaliti quyidagi tartibda qidiriladi:

1. muhit o'zgaruvchisi `ELEVENLABS_API_KEY`;
2. `KODLAB_REEL_ENV` ko'rsatgan fayl;
3. repo ichidagi `.env` fayli (`.env.example`'dan nusxa oling);
4. `~/.kodlab-reel/.env`.

`.env` gitignore'da turadi.

Kompyuterga xos sozlamalar (loyihalar papkasi, kalit fayli, kanalning voice profili) `local.md` faylida saqlanadi. Uni `local.example.md`'dan nusxa olib to'ldiring. Bu fayl ham gitignore'da.

## Ishlatish

Agent'dan shunday deb so'rash kifoya: "Kodlab uchun reels yasab ber: ...".

Qo'lda ishlatish uchun:

```bash
python -I scripts/new.py ../reel-<name> --brand kodlab           # loyiha papkasi
python -I scripts/render.py work/composition/index.html sheet work/sheet.png
python -I scripts/render.py work/composition/index.html frames work/frames
python -I scripts/mix.py --work work --voice voice/voice/voice.wav --music vol-9
python -I scripts/encode.py --work work --out out/<name>.mp4 --poster 3.9
```

Tayyor namuna `examples/excel-reel/` papkasida: ssenariy, so'z vaqtlari, kompozitsiya va caption.

## Brend fayllari

`brands/` papkasi gitignore'da. Mijozlar haqidagi ma'lumot faqat shu kompyuterda qoladi. Repo'da faqat bo'sh namuna (`brands/_example/`) bor.

## Qoidalar

- Isbot to'qib chiqarilmaydi: mijoz, raqam yoki natija faqat haqiqiy va egasi rozi bo'lsa ko'rsatiladi.
- Skill hech narsani joylamaydi. Videoni foydalanuvchining o'zi joylaydi.
- Musiqa CC BY 4.0 litsenziyasida. Har bir caption oxirida kredit qatori bo'lishi shart (`assets/LICENSE.md`).

## Litsenziya

Repo'ning o'z kodi MIT litsenziyasida (`LICENSE`). Boshqalardan olingan qismlar o'z litsenziyasini saqlaydi; ro'yxati `CREDITS.md`'da.
