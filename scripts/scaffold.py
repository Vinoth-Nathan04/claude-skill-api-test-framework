#!/usr/bin/env python3
"""Copy the API test framework template into a target directory.

Usage:
    python scaffold.py <target-dir> [--dry-run]

Existing files are never overwritten - they are listed as skipped so you can
merge by hand. Prints a summary of created / skipped files.
"""
import argparse
import shutil
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="directory to scaffold into (created if missing)")
    ap.add_argument("--dry-run", action="store_true", help="show what would happen, write nothing")
    args = ap.parse_args()

    target = Path(args.target).resolve()
    created, skipped = [], []

    for src in sorted(TEMPLATE.rglob("*")):
        if src.is_dir() or "__pycache__" in src.parts:
            continue
        rel = src.relative_to(TEMPLATE)
        dest = target / rel
        if dest.exists():
            skipped.append(rel)
            continue
        created.append(rel)
        if not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)

    prefix = "[dry-run] would create" if args.dry_run else "created"
    print(f"Target: {target}")
    for rel in created:
        print(f"  {prefix}: {rel.as_posix()}")
    for rel in skipped:
        print(f"  skipped (exists): {rel.as_posix()}")
    print(f"\n{len(created)} created, {len(skipped)} skipped.")
    if created and not args.dry_run:
        print("\nNext: python -m venv venv && activate it && pip install -r requirements.txt"
              "\n      copy .env.example to .env and fill in BASE_URL / auth"
              "\n      pytest --collect-only -q   then   pytest -m mock")
    return 0


if __name__ == "__main__":
    sys.exit(main())
