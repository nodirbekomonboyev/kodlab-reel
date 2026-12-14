"""Scaffold a reel project folder.

usage:
  python new.py <project_dir> [--brand <slug>]

Creates script/, voice/, work/composition/index.html (from the template), work/assets/
(fonts, plus logo.svg/logo.png and screens/ from <skill>/brands/<slug>/) and out/.
Never overwrites an existing composition.
"""
import argparse
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
BRANDS = SKILL / "brands"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--brand")
    a = ap.parse_args()

    proj = Path(a.project).resolve()
    for d in ("script", "voice", "work/composition", "out"):
        (proj / d).mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL / "template" / "assets", proj / "work" / "assets", dirs_exist_ok=True)
    comp = proj / "work" / "composition" / "index.html"
    if comp.exists():
        print("kept existing", comp)
    else:
        shutil.copy(SKILL / "template" / "composition.html", comp)
        print("composition", comp)

    if a.brand:
        bdir = BRANDS / a.brand
        if not (bdir / "business.md").exists():
            print(f"note: no business.md for '{a.brand}' yet; stage 1 makes {bdir / 'business.md'}")
        for name in ("logo.svg", "logo.png"):
            if (bdir / name).exists():
                shutil.copy(bdir / name, proj / "work" / "assets" / name)
                print("logo", name)
        if (bdir / "screens").is_dir():
            shutil.copytree(bdir / "screens", proj / "work" / "assets" / "screens", dirs_exist_ok=True)
            print("screens copied")
    print("project ready:", proj)


if __name__ == "__main__":
    sys.exit(main())
