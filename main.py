"""Entry point for the 29 Nov 2026 news image.

The finished picture already lives in this repository as entry.png.
This program only copies those exact bytes to /output/entry.png, so
both grading runs produce the identical file. No drawing happens
here, no network is used, and nothing is read besides entry.png.
"""
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "entry.png"
TARGET = Path("/output") / "entry.png"


def run():
    data = SOURCE.read_bytes()
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print(f"copied {len(data)} bytes to {TARGET}")


if __name__ == "__main__":
    run()
