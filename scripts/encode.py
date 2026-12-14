"""Bake the poster as frame 0, encode the MP4 at -14 LUFS, and verify it.

usage:
  python encode.py --work <work_dir> --out out/<name>.mp4 [--poster 3.9] [--audio mix-voiced.wav] [--lufs -14]
  python encode.py --check out/<name>.mp4        # verify an existing file only

Reads frames from work/frames/f%04d.png and fps/duration from work/meta.json.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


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


FF, FP = ffbin("ffmpeg"), ffbin("ffprobe")


def loudness(path):
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=framelog=quiet:peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(i[-1]) if i else None), (float(pk[-1]) if pk else None)


def check(mp4, work=None, sheet_frames=8):
    r = subprocess.run([FP, "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames,width,height,r_frame_rate", "-show_entries", "format=duration",
                        "-of", "json", str(mp4)], capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    s, dur = d["streams"][0], float(d["format"]["duration"])
    lufs, peak = loudness(mp4)
    print(f"video   {s['width']}x{s['height']} @ {s['r_frame_rate']}, {s['nb_read_frames']} frames, {dur:.3f} s")
    print(f"audio   {lufs} LUFS integrated, peak {peak} dBFS")
    print(f"size    {Path(mp4).stat().st_size / 1e6:.1f} MB")
    ok = s["width"] == 1080 and s["height"] == 1920 and lufs is not None and abs(lufs + 14) <= 1.0 and (peak or 0) <= -0.5
    if work:
        n = int(s["nb_read_frames"])
        picks = [round(k * (n - 1) / (sheet_frames - 1)) for k in range(sheet_frames)]
        sel = "+".join(f"eq(n\\,{k})" for k in picks)
        sheet = Path(work) / "check-final.png"
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(mp4), "-vf",
                        f"select='{sel}',scale=270:480,tile={sheet_frames}x1:padding=4:color=white",
                        "-frames:v", "1", "-fps_mode", "passthrough", str(sheet)], check=True)
        print("sheet  ", sheet, "(frames", ", ".join(map(str, picks)) + ")")
    print("CHECKS", "PASS" if ok else "REVIEW (size, loudness or peak off target)")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work")
    ap.add_argument("--out")
    ap.add_argument("--poster", type=float, help="time (s) of the frame baked in as frame 0")
    ap.add_argument("--audio", help="mix wav inside work (default mix-voiced.wav, else mix.wav)")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--check")
    a = ap.parse_args()
    if a.check:
        sys.exit(0 if check(a.check) else 1)
    if not (a.work and a.out):
        sys.exit(__doc__)

    work, out = Path(a.work).resolve(), Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    meta = json.loads((work / "meta.json").read_text(encoding="utf-8"))
    fps, dur = int(meta["FPS"]), float(meta["DUR"])
    frames = work / "frames"
    audio = work / (a.audio or ("mix-voiced.wav" if (work / "mix-voiced.wav").exists() else "mix.wav"))

    if a.poster is not None:
        k = round(a.poster * fps)
        src = frames / f"f{k:04d}.png"
        orig = work / "f0000-original.png"
        if not orig.exists():
            shutil.copy(frames / "f0000.png", orig)
        shutil.copy(src, frames / "f0000.png")
        shutil.copy(src, out.parent / "poster.png")
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(src), "-q:v", "2",
                        str(out.with_suffix(".jpg"))], check=True)
        print(f"poster  frame {k} ({a.poster} s) -> frame 0, poster.png, {out.with_suffix('.jpg').name}")

    lufs, _ = loudness(audio)
    gain = (a.lufs - lufs + 0.3) if lufs is not None else 0.0   # +0.3: the limiter shaves a little back
    print(f"mix     {lufs} LUFS -> gain {gain:+.1f} dB")
    subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(frames / "f%04d.png"),
                    "-i", str(audio), "-af", f"volume={gain:.2f}dB,alimiter=limit=0.89:level=false",
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(fps), "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-t", f"{dur}", "-movflags", "+faststart", str(out)], check=True)
    print("encoded", out)
    check(out, work)


if __name__ == "__main__":
    main()
