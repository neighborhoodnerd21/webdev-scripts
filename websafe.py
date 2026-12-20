#!/usr/bin/env python3

# Vibe-Coded with Gemini but competantly reviewed by NN21

import argparse
import re
import unicodedata
from pathlib import Path

DEFAULT_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".svg"}


def slugify_filename(stem: str) -> str:
    """Convert a filename stem into a clean, URL-safe web slug."""
    normalized = unicodedata.normalize("NFKD", stem)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    slug = ascii_text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    return slug or "file"


def normalize_extensions(ext_list: list[str]) -> set[str]:
    """Ensure user-supplied extensions start with a dot and are lowercase."""
    return {
        ext.lower() if ext.startswith(".") else f".{ext.lower()}" for ext in ext_list
    }


def rename_files_for_web(
    dry_run: bool = False,
    allowed_exts: set[str] | None = DEFAULT_EXTENSIONS,
):
    cwd = Path.cwd()
    files = sorted([f for f in cwd.iterdir() if f.is_file()])

    if not files:
        print("No files found in the current directory.")
        return

    renamed_count = 0
    # Track planned names during --dry-run to accurately simulate collision handling
    planned_names = {f.name for f in files}

    for file_path in files:
        if file_path.name.startswith("."):
            continue

        clean_ext = file_path.suffix.lower()
        if allowed_exts is not None and clean_ext not in allowed_exts:
            continue

        clean_stem = slugify_filename(file_path.stem)
        target_name = f"{clean_stem}{clean_ext}"

        if file_path.name == target_name:
            continue

        # Prevent overwriting existing or newly planned filenames
        counter = 1
        while target_name in planned_names:
            target_name = f"{clean_stem}-{counter}{clean_ext}"
            counter += 1

        planned_names.discard(file_path.name)
        planned_names.add(target_name)
        target_path = cwd / target_name

        if dry_run:
            print(f"[DRY RUN] Would rename: '{file_path.name}' -> '{target_name}'")
        else:
            file_path.rename(target_path)
            print(f"Renamed: '{file_path.name}' -> '{target_name}'")

        renamed_count += 1

    if renamed_count == 0:
        print("No matching files needed renaming.")
    elif dry_run:
        print(f"\nDry run complete. {renamed_count} file(s) would be renamed.")
    else:
        print(f"\nDone. Renamed {renamed_count} file(s).")


def main():
    parser = argparse.ArgumentParser(
        prog="web-rename",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Rename files in the current directory into lowercase, URL-safe web slugs.\n"
            "Replaces spaces and symbols with hyphens, strips accents, and prevents\n"
            "overwrites by appending -1, -2, etc. when duplicate names occur."
        ),
    )
    parser.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="Preview filename changes without modifying files on disk.",
    )
    parser.add_argument(
        "-e",
        "--ext",
        nargs="+",
        help="Only rename matching extensions (e.g., -e jpg png). Defaults to common web images.",
    )
    parser.add_argument(
        "-a",
        "--all",
        action="store_true",
        help="Rename all non-hidden files regardless of extension.",
    )

    args = parser.parse_args()

    if args.all:
        allowed_exts = None
    elif args.ext:
        allowed_exts = normalize_extensions(args.ext)
    else:
        allowed_exts = DEFAULT_EXTENSIONS

    rename_files_for_web(dry_run=args.dry_run, allowed_exts=allowed_exts)

if __name__ == "__main__":
    main()

