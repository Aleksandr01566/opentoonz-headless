#!/usr/bin/env python3
"""Extract a GIF into numbered PNG frames and preserve per-frame timing."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from PIL import Image


def extract_gif(source: Path, output_dir: Path) -> tuple[int, int]:
    if not source.is_file():
        raise FileNotFoundError(f"GIF not found: {source}")

    output_dir.mkdir(parents=True, exist_ok=True)
    timing_path = output_dir / "frames.csv"

    count = 0
    total_ms = 0
    with Image.open(source) as gif, timing_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["frame", "duration_ms", "cumulative_start_ms", "width", "height"])

        width, height = gif.size
        for index in range(getattr(gif, "n_frames", 1)):
            gif.seek(index)
            # Pillow composites GIF frame updates when seeking through the animation.
            frame = gif.convert("RGBA")
            duration = int(gif.info.get("duration", 100) or 100)
            filename = f"frame_{index + 1:06d}.png"
            frame.save(output_dir / filename, format="PNG")
            writer.writerow([filename, duration, total_ms, width, height])
            total_ms += duration
            count += 1

    return count, total_ms


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gif", type=Path, help="Source animated GIF")
    parser.add_argument("--out", type=Path, default=Path("work/gif_frames"))
    args = parser.parse_args()

    count, duration_ms = extract_gif(args.gif, args.out)
    seconds = duration_ms / 1000
    fps = count / seconds if seconds > 0 else 0
    print(f"Extracted {count} frames to: {args.out}")
    print(f"Duration: {seconds:.3f} s")
    print(f"Average frame rate: {fps:.3f} fps")
    print(f"Frame timing: {args.out / 'frames.csv'}")


if __name__ == "__main__":
    main()
