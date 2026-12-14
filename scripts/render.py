"""Render a composition (window.renderAt(t)) frame by frame with headless Chrome.

usage:
  python render.py <composition.html> stills <out_dir> t1 t2 ...  # full-size stills, safe-zone guides on
  python render.py <composition.html> sheet <out.png> t1 t2 ...   # the same stills tiled into one contact sheet
  python render.py <composition.html> frames <out_dir>            # every frame + sfx.json and meta.json next to out_dir
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright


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


# load every declared font face, then wait for images; also run after each frame so swapped <img> sources are decoded
READY = """async () => {
    await document.fonts.ready;
    await Promise.all(Array.from(document.fonts).map(f => f.load().catch(() => {})));
    await Promise.all(Array.from(document.images).filter(i => i.src).map(i =>
        i.complete ? i.decode().catch(() => {}) : new Promise(r => { i.onload = i.onerror = r; })));
}"""
IMAGES = """async () => { await Promise.all(Array.from(document.images).filter(i => i.src).map(i =>
    i.complete ? i.decode().catch(() => {}) : new Promise(r => { i.onload = i.onerror = r; }))); }"""


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    comp, mode, out = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3])
    times = [float(x) for x in sys.argv[4:]]
    if mode not in ("stills", "sheet", "frames"):
        sys.exit(__doc__)
    if mode == "sheet":
        tmp = Path(tempfile.mkdtemp(prefix="sheet-"))
        shots = tmp
    else:
        out.mkdir(parents=True, exist_ok=True)
        shots = out

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True, args=["--force-color-profile=srgb"])
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page.goto(comp.as_uri(), wait_until="load")
        page.evaluate(READY)
        loaded = page.evaluate("Array.from(document.fonts).filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight)")
        print("fonts loaded:", sorted(set(loaded)))
        meta = page.evaluate("window.META")

        if mode in ("stills", "sheet"):
            page.evaluate("window.setGuides && window.setGuides(true)")
            for k, t in enumerate(times):
                page.evaluate(f"renderAt({t})")
                page.evaluate(IMAGES)
                name = f"s{k:02d}.png" if mode == "sheet" else f"still-{t:06.2f}.png"
                page.screenshot(path=str(shots / name))
            page.evaluate("window.setGuides && window.setGuides(false)")
        else:
            (out.parent / "sfx.json").write_text(json.dumps(page.evaluate("window.SFX || []"), indent=1), encoding="utf-8")
            (out.parent / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
            n = meta["frames"]
            for i in range(n):
                page.evaluate(f"renderAt({i / meta['FPS']})")
                page.evaluate(IMAGES)
                page.screenshot(path=str(out / f"f{i:04d}.png"))
                if i % 60 == 0:
                    print("frame", i, "/", n, flush=True)
            print("done", n)
        browser.close()

    if mode == "sheet":
        cols = min(7, len(times))
        rows = (len(times) + cols - 1) // cols
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([ffbin("ffmpeg"), "-y", "-loglevel", "error", "-i", str(tmp / "s%02d.png"),
                        "-vf", f"scale=270:480,tile={cols}x{rows}:padding=6:color=white",
                        "-frames:v", "1", str(out)], check=True)
        shutil.rmtree(tmp, ignore_errors=True)
        print("sheet ->", out)


if __name__ == "__main__":
    main()
