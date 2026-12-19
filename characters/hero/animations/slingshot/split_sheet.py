#!/usr/bin/env python3
"""Split a 5x3 animation sheet into ordered PNG frames.

Usage:
  python split_sheet.py input.png --out frames
  python split_sheet.py input.png --out frames --cols 5 --rows 3

This uses equal-sized cells. If a sheet has irregular gutters or panel widths,
pre-crop/align it first or extend the boundary logic for that sheet.
"""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--out", type=Path, default=Path("frames"))
    parser.add_argument("--cols", type=int, default=5)
    parser.add_argument("--rows", type=int, default=3)
    args = parser.parse_args()

    if args.cols < 1 or args.rows < 1:
        parser.error("--cols and --rows must be positive")

    with Image.open(args.image) as source:
        image = source.convert("RGBA")
        width, height = image.size
        args.out.mkdir(parents=True, exist_ok=True)

        index = 1
        for row in range(args.rows):
            top = round(row * height / args.rows)
            bottom = round((row + 1) * height / args.rows)
            for col in range(args.cols):
                left = round(col * width / args.cols)
                right = round((col + 1) * width / args.cols)
                frame = image.crop((left, top, right, bottom))
                frame.save(args.out / f"frame_{index:02d}.png", optimize=True)
                index += 1

    print(f"Exported {index - 1} frames to {args.out}")


if __name__ == "__main__":
    main()
