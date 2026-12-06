"""Build dist/learn-like-a-newborn.zip for upload to the Claude app.

Usage: python -I scripts/package_skill.py
Runs check_skill.py first and refuses to package if it fails.
The zip holds one top-level folder, learn-like-a-newborn/, with SKILL.md inside.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "learn-like-a-newborn"
OUT = ROOT / "dist" / "learn-like-a-newborn.zip"


def main():
    check = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "check_skill.py")])
    if check.returncode:
        sys.exit("check_skill.py failed: not packaging")
    OUT.parent.mkdir(exist_ok=True)
    files = sorted(p for p in SKILL.rglob("*") if p.is_file())
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, Path(SKILL.name) / f.relative_to(SKILL))
    print(f"wrote {OUT.relative_to(ROOT)} ({len(files)} files, {OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
