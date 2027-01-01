#!/usr/bin/env python3
"""
Unified build runner for Tier 1 Starter 5-Weapon Set + Combat VFX + FPV + 3D Tester.
Works cross-platform on macOS, Linux, and Windows.

Usage:
    python3 build_all.py          # Rebuild weapons, VFX, FPV, and index.html
    python3 build_all.py --zip    # Also repackage Tier1_Starter_5Weapons_MMOItems_VFX_Pack.zip
"""

import argparse
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    ("Weapons (java_block + 4-Stage Bow + 3D Arrow + MMOItems)", "build_weapons.py"),
    ("Combat VFX (BetterModel/ModelEngine + MythicMobs)", "build_vfx.py"),
    ("Shared BetterModel FPV Rigs (pri_/pra_/prfa_/pla_/plfa_)", "build_bettermodel_fpv.py"),
    ("3D Interactive Tester (index.html)", "build_5weapon_tester.py"),
]

ZIP_NAME = "Tier1_Starter_5Weapons_MMOItems_VFX_Pack.zip"
ZIP_INCLUDES = [
    "01_Weapons_MMOItems",
    "02_Combat_VFX_ModelEngine",
    "03_FPV_BetterModel",
    "README.md",
    "index.html",
]


def run_step(label: str, script: str) -> None:
    print(f"==> Building {label} ({script})...")
    subprocess.run([sys.executable, os.path.join(ROOT, script)], cwd=ROOT, check=True)


def build_zip() -> None:
    out_path = os.path.join(ROOT, ZIP_NAME)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in ZIP_INCLUDES:
            full = os.path.join(ROOT, rel)
            if os.path.isfile(full):
                zf.write(full, rel)
            elif os.path.isdir(full):
                for dirpath, _, filenames in os.walk(full):
                    for fn in sorted(filenames):
                        if fn == ".DS_Store":
                            continue
                        fpath = os.path.join(dirpath, fn)
                        zf.write(fpath, os.path.relpath(fpath, ROOT))
    print(f"==> Packaged {ZIP_NAME} ({os.path.getsize(out_path) / 1024:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Tier 1 Starter 5-Weapon Set")
    parser.add_argument("--zip", action="store_true", help="Also repackage the release ZIP")
    args = parser.parse_args()

    for label, script in STEPS:
        run_step(label, script)

    if args.zip:
        build_zip()

    print("All builds completed successfully.")


if __name__ == "__main__":
    main()
