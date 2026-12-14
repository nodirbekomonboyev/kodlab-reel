"""Mix the music bed, the SFX cues (work/sfx.json) and an optional voice track with ffmpeg.

usage:
  python mix.py --work <work_dir> [--voice voice.wav] [--music vol-9|vol-11|<file.mp3>] [--offset 1.07] [--out mix-voiced.wav]

Reads the duration from work/meta.json (written by render.py frames).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
# known tracks: file, first beat in seconds (so beat 1 lands on video t=0). Both 114.84 BPM.
TRACKS = {
    "vol-9": ("happy-beats-business-moves-vol-9-by-ende-dot-app.mp3", 1.07),
    "vol-11": ("happy-beats-business-moves-vol-11-by-ende-dot-app.mp3", 1.60),
}


def ffbin(name):
    p = shutil.which(name)
    if p:
        return p
    la = os.environ.get("LOCALAPPDATA")
    if la:
        c = Path(la) / "Microsoft" / "WinGet" / "Links" / f"{name}.exe"
        if c.exists():
            return str(c)
    sys.exit(f"{name} not found (install ffmpeg or add it to PATH)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--voice")
    ap.add_argument("--music", default="vol-9")
    ap.add_argument("--offset", type=float)
    ap.add_argument("--sfx-dir", default=str(ASSETS / "sfx"))
    ap.add_argument("--out")
    a = ap.parse_args()

    work = Path(a.work).resolve()
    meta = json.loads((work / "meta.json").read_text(encoding="utf-8"))
    dur = float(meta["DUR"])
    if a.music in TRACKS:
        music, offset = ASSETS / "music" / TRACKS[a.music][0], TRACKS[a.music][1]
    else:
        music, offset = Path(a.music), 0.0
    if a.offset is not None:
        offset = a.offset
    voice = Path(a.voice).resolve() if a.voice else None
    out = work / (a.out or ("mix-voiced.wav" if voice else "mix.wav"))
    sfx_dir = Path(a.sfx_dir)
    sfx_gain = 0.8 if voice else 1.0    # effects step back a little while someone talks

    audio = work / "audio"
    audio.mkdir(exist_ok=True)
    cues = json.loads((work / "sfx.json").read_text(encoding="utf-8"))
    inputs = ["-ss", f"{offset}", "-t", f"{dur}", "-i", str(music)]
    chains = [("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,"
               f"afade=t=in:st=0:d=0.04,afade=t=out:st={dur - 1.2}:d=1.2,volume={0.55 if voice else 0.62}")
              + ("[m0]" if voice else "[m]")]
    labels = ["[m]"]
    if voice:
        vi = len(cues) + 1
        # narration: gentle high-pass; one copy is heard, the other ducks the music under it
        chains.append(f"[{vi}:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,"
                      "volume=1.15,asplit=2[vo][vkey]")
        chains.append("[m0][vkey]sidechaincompress=threshold=0.02:ratio=9:attack=15:release=380:knee=4[m]")
        labels.append("[vo]")
    for i, c in enumerate(cues, start=1):
        src = sfx_dir / c["f"]
        if not src.exists():
            sys.exit(f"missing SFX file: {src} (cue at {c['t']} s)")
        dst = audio / c["f"].replace("/", "_")
        if not dst.exists():
            shutil.copy(src, dst)
        inputs += ["-i", str(dst)]
        ms = max(0, int(round(c["t"] * 1000)))
        chains.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                      f"adelay={ms}|{ms},volume={c['v'] * sfx_gain:.3f}[s{i}]")
        labels.append(f"[s{i}]")
    if voice:
        inputs += ["-i", str(voice)]
    graph = ";".join(chains) + ";" + "".join(labels) + (
        f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,"
        f"atrim=0:{dur},alimiter=limit=0.89:level=false[out]")
    (work / "mix-filter.txt").write_text(graph, encoding="utf-8")
    subprocess.run([ffbin("ffmpeg"), "-y", "-loglevel", "error", *inputs, "-/filter_complex", str(work / "mix-filter.txt"),
                    "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", str(out)], check=True)
    print("mixed", len(cues), "cues", "+ voice" if voice else "", "->", out)


if __name__ == "__main__":
    main()
