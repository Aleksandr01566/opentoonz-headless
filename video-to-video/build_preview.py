#!/usr/bin/env python3
"""Build a timing-aware MP4 preview and contact sheet from extracted GIF frames."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--frames", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    rows = list(csv.DictReader((args.frames / "frames.csv").open(encoding="utf-8")))
    if not rows:
        raise SystemExit("No frames found in frames.csv")

    # Contact sheet: sample up to 30 frames evenly across the sequence.
    count = min(30, len(rows))
    indices = sorted({round(i * (len(rows) - 1) / max(1, count - 1)) for i in range(count)})
    thumbs = []
    for idx in indices:
        im = Image.open(args.frames / rows[idx]["frame"]).convert("RGB")
        im.thumbnail((320, 180))
        tile = Image.new("RGB", (340, 220), "white")
        tile.paste(im, ((340 - im.width) // 2, 8))
        ImageDraw.Draw(tile).text((10, 192), f"Frame {idx + 1}  |  {rows[idx]['duration_ms']} ms", fill="black")
        thumbs.append(tile)

    cols = 3
    sheet = Image.new("RGB", (cols * 340, ((len(thumbs) + cols - 1) // cols) * 220), "#dddddd")
    for n, tile in enumerate(thumbs):
        sheet.paste(tile, ((n % cols) * 340, (n // cols) * 220))
    sheet.save(args.out / "contact_sheet.jpg", quality=90)

    # FFmpeg concat demuxer preserves each original GIF frame duration.
    concat = args.out / "frames.txt"
    with concat.open("w", encoding="utf-8") as f:
        for row in rows:
            path = (args.frames / row["frame"]).resolve().as_posix().replace("'", "'\\''")
            f.write(f"file '{path}'\n")
            f.write(f"duration {max(0.01, int(row['duration_ms']) / 1000):.6f}\n")
        last = (args.frames / rows[-1]["frame"]).resolve().as_posix().replace("'", "'\\''")
        f.write(f"file '{last}'\n")

    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-vsync", "vfr", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(args.out / "source_preview.mp4"),
    ]
    subprocess.run(cmd, check=True)
    print(f"Built preview for {len(rows)} frames: {args.out}")


if __name__ == "__main__":
    main()
