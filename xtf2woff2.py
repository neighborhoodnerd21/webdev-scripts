#!/usr/bin/env python3

# Vibe-Coded with Gemini and reviewed by NN21

import argparse
import subprocess
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Compress all .ttf and .otf font files in the current working directory to .woff2 using woff2_compress."
    )
    parser.add_argument(
        "--clean",
        "--remove",
        action="store_true",
        help="Delete the original .ttf/.otf file after successful compression.",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip compression if a matching .woff2 file already exists.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview files that would be compressed or removed without modifying anything.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    directory = Path.cwd()
    valid_extensions = {".ttf", ".otf"}

    font_files = [
        f for f in directory.iterdir()
        if f.is_file() and f.suffix.lower() in valid_extensions
    ]

    if not font_files:
        print("No .ttf or .otf files found in the current directory.")
        return

    for font_path in font_files:
        woff2_path = font_path.with_suffix(".woff2")

        if args.skip_existing and woff2_path.is_file():
            print(f"Skipping {font_path.name} ({woff2_path.name} already exists)...")
            continue

        if args.dry_run:
            print(f"[DRY RUN] Would compress: {font_path.name} -> {woff2_path.name}")
            if args.clean:
                print(f"[DRY RUN] Would remove original: {font_path.name}")
            continue

        print(f"Compressing {font_path.name}...")
        subprocess.run(["woff2_compress", str(font_path)], check=True)

        if args.clean:
            if woff2_path.is_file():
                font_path.unlink()
                print(f"Removed original: {font_path.name}")
            else:
                print(f"Warning: {woff2_path.name} not found; kept {font_path.name}")


if __name__ == "__main__":
    main()
