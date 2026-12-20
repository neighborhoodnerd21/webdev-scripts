#!/usr/bin/env python3

# Vibe-Coded with Gemini and reviewed by NN21
# requires the installation of ImageMagick
# e.g. "brew install imagemagick-full"

import argparse
import shutil
import subprocess
from pathlib import Path

# Common responsive widths for srcset
TARGET_WIDTHS = [480, 768, 1024, 1280, 1600, 1920]

# Input image extensions (excluding .avif)
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# Path prefix used inside the generated HTML markup
HTML_IMG_PATH = "./public/img"


def get_imagemagick_cmd() -> str:
    """Use 'magick' (ImageMagick v7) if available, otherwise fall back to 'convert' (v6)."""
    if shutil.which("magick"):
        return "magick"
    if shutil.which("convert"):
        return "convert"
    raise RuntimeError(
        "ImageMagick ('magick' or 'convert') is not installed or not in PATH."
    )


def build_picture_html(
    avif_entries: list[str], webp_entries: list[str], fallback_name: str
) -> str:
    """Generate clean, responsive <picture> HTML markup."""
    prefix = HTML_IMG_PATH.rstrip("/")
    avif_srcset = ",\n      ".join(avif_entries)
    webp_srcset = ",\n      ".join(webp_entries)
    fallback_src = f"{prefix}/{fallback_name}"

    return f"""<picture>
  <source
    type="image/avif"
    srcset="
      {avif_srcset}
    "
    sizes="100vw"
  />
  <source
    type="image/webp"
    srcset="
      {webp_srcset}
    "
    sizes="100vw"
  />
  <img
    src="{fallback_src}"
    alt=""
    loading="lazy"
    decoding="async"
  />
</picture>
"""


def generate_srcset_images():
    im_cmd = get_imagemagick_cmd()
    cwd = Path.cwd()
    output_dir = cwd / "srcset"
    output_dir.mkdir(exist_ok=True)
    prefix = HTML_IMG_PATH.rstrip("/")

    image_files = [
        f
        for f in cwd.iterdir()
        if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
    ]

    if not image_files:
        print("No supported image files found in the current directory.")
        return

    for img_path in image_files:
        print(f"Processing: {img_path.name}")
        avif_srcset_entries = []
        webp_srcset_entries = []

        for width in TARGET_WIDTHS:
            # 1. Generate AVIF variant (tuned quality 62)
            avif_name = f"{img_path.stem}-{width}w.avif"
            avif_path = output_dir / avif_name
            subprocess.run(
                [
                    im_cmd,
                    str(img_path),
                    "-resize",
                    f"{width}x>",
                    "-strip",
                    "-quality",
                    "62",
                    str(avif_path),
                ],
                check=True,
            )
            avif_srcset_entries.append(f"{prefix}/{avif_name} {width}w")
            print(f"  -> Created {avif_name}")

            # 2. Generate WebP variant (tuned quality 82)
            webp_name = f"{img_path.stem}-{width}w.webp"
            webp_path = output_dir / webp_name
            subprocess.run(
                [
                    im_cmd,
                    str(img_path),
                    "-resize",
                    f"{width}x>",
                    "-strip",
                    "-quality",
                    "82",
                    str(webp_path),
                ],
                check=True,
            )
            webp_srcset_entries.append(f"{prefix}/{webp_name} {width}w")
            print(f"  -> Created {webp_name}")

        # 3. Generate a single JPG fallback at the largest target width
        fallback_width = TARGET_WIDTHS[-1]
        fallback_name = f"{img_path.stem}-{fallback_width}w.jpg"
        fallback_path = output_dir / fallback_name
        subprocess.run(
            [
                im_cmd,
                str(img_path),
                "-background",
                "white",
                "-alpha",
                "remove",
                "-alpha",
                "off",
                "-resize",
                f"{fallback_width}x>",
                "-strip",
                "-quality",
                "85",
                str(fallback_path),
            ],
            check=True,
        )
        print(f"  -> Created fallback {fallback_name}")

        # 4. Write matching <picture> HTML snippet to a dedicated file
        html_content = build_picture_html(
            avif_srcset_entries, webp_srcset_entries, fallback_name
        )
        html_path = output_dir / f"{img_path.stem}.html"
        html_path.write_text(html_content, encoding="utf-8")
        print(f"  -> Saved markup to {html_path.name}\n")


def main():
    parser = argparse.ArgumentParser(
        prog="make-srcset",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "Generate responsive AVIF and WebP image sets plus <picture> HTML snippets\n"
            "for all .jpg, .jpeg, .png, and .webp images in the current directory.\n\n"
            "Outputs are saved into a ./srcset/ subfolder:\n"
            "  - Resized .avif and .webp files (480w to 1920w)\n"
            "  - A single 1920w .jpg fallback image\n"
            "  - A <filename>.html snippet using './public/img' paths"
        ),
    )
    parser.parse_args()
    generate_srcset_images()


if __name__ == "__main__":
    main()
