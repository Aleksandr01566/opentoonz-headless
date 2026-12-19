#!/usr/bin/env python3
"""Crop the numbered 5x3 slingshot sheet using measured panel boundaries.

The source sheet has uneven row gutters, so equal-width/equal-height slicing is
not appropriate. Coordinates are measured against the supplied 1328x768 sheet.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import argparse

X_BASE = (64, 304, 544, 784, 1024, 1264)
Y_BASE = (12, 268, 510, 756)
BASE_SIZE = (1328, 768)


def remove_guide_line(frame: Image.Image) -> None:
    """Remove long, pale horizontal guide-line runs without painting over art."""
    px = frame.load()
    w, h = frame.size
    for y in range(1, h - 1):
        run = []
        for x in range(w):
            r, g, b, a = px[x, y]
            pale_gray = a > 0 and 165 <= r <= 235 and 165 <= g <= 235 and 165 <= b <= 235 and max(r, g, b) - min(r, g, b) < 12
            if pale_gray:
                run.append(x)
            else:
                if len(run) >= 30:
                    for xx in run:
                        above = px[xx, y - 1][:3]
                        below = px[xx, y + 1][:3]
                        if min(above) > 238 and min(below) > 238:
                            px[xx, y] = (255, 255, 255, 255)
                run = []
        if len(run) >= 30:
            for xx in run:
                above = px[xx, y - 1][:3]
                below = px[xx, y + 1][:3]
                if min(above) > 238 and min(below) > 238:
                    px[xx, y] = (255, 255, 255, 255)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    parser.add_argument("--out", type=Path, default=Path("frames"))
    parser.add_argument("--gif", type=Path, default=Path("slingshot_preview.gif"))
    parser.add_argument("--fps", type=int, default=12)
    args = parser.parse_args()
    if args.fps < 1:
        parser.error("--fps must be positive")

    with Image.open(args.image) as im:
        sheet = im.convert("RGBA")
    width, height = sheet.size
    # The measured guide coordinates were taken on a 1328x768 preview; scale
    # them to the uploaded original (1344x756) without changing panel layout.
    X = tuple(round(v * width / BASE_SIZE[0]) for v in X_BASE)
    Y = tuple(round(v * height / BASE_SIZE[1]) for v in Y_BASE)
    canvas_size = (max(b - a for a, b in zip(X, X[1:])), max(b - a for a, b in zip(Y, Y[1:])))

    args.out.mkdir(parents=True, exist_ok=True)
    frames = []
    idx = 1
    for row in range(3):
        for col in range(5):
            crop = sheet.crop((X[col], Y[row], X[col + 1], Y[row + 1]))
            # Remove the printed cell number in the otherwise empty upper-left corner.
            ImageDraw.Draw(crop).rectangle((0, 0, 42, 30), fill=(255, 255, 255, 255))
            canvas = Image.new("RGBA", canvas_size, (255, 255, 255, 255))
            canvas.alpha_composite(crop, (0, 0))
            remove_guide_line(canvas)
            path = args.out / f"frame_{idx:02d}.png"
            canvas.save(path, optimize=True)
            frames.append(canvas.convert("RGB"))
            idx += 1

    duration = round(1000 / args.fps)
    args.gif.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(args.gif, save_all=True, append_images=frames[1:],
                   duration=duration, loop=0, optimize=True, disposal=2)
    print(f"Exported {len(frames)} corrected frames and {args.gif} at {args.fps} fps")


if __name__ == "__main__":
    main()
