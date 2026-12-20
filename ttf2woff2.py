#!/usr/bin/env python3

import subprocess
from pathlib import Path

directory = Path.cwd()
valid_extensions = {".ttf", ".otf"}

font_files = [
    f for f in directory.iterdir()
    if f.is_file() and f.suffix.lower() in valid_extensions
]

if not font_files:
    print("No .ttf or .otf files found in the current directory.")

for font_path in font_files:
    print(f"Compressing {font_path.name}...")
    subprocess.run(["woff2_compress", str(font_path)], check=True)

