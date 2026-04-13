"""Download 50 seed images from picsum.photos into a target directory.

Usage:
    python download_images.py [target_dir]

The default target_dir is ./images (relative to this script).
The images are named seed_001.jpg … seed_050.jpg, matching the DB seed SQL.
"""

from __future__ import annotations

import os
import sys
import time
import urllib.request


def download_seed_images(target_dir: str) -> None:
    os.makedirs(target_dir, exist_ok=True)
    total = 50

    for i in range(1, total + 1):
        filename = f"seed_{i:03d}.jpg"
        filepath = os.path.join(target_dir, filename)

        if os.path.exists(filepath):
            print(f"[{i}/{total}] {filename} already exists, skipping.")
            continue

        url = f"https://picsum.photos/seed/photo{i}/800/600"
        print(f"[{i}/{total}] Downloading {filename} from {url} ...")
        try:
            urllib.request.urlretrieve(url, filepath)
        except Exception as e:
            print(f"  ERROR: {e}")
            continue

        time.sleep(0.3)

    print(f"\nDone. {total} seed images in {target_dir}")


if __name__ == "__main__":
    dest = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "images")
    download_seed_images(dest)
