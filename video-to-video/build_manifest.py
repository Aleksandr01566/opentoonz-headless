#!/usr/bin/env python3
"""Write a deterministic manifest for all extracted GIF sequences."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()

    root = args.root
    sequences = []
    for frames_csv in sorted(root.glob("*/frames/frames.csv")):
        rows = list(csv.DictReader(frames_csv.open(encoding="utf-8")))
        if not rows:
            raise SystemExit(f"Empty frame sequence: {frames_csv}")
        durations = [int(row["duration_ms"]) for row in rows]
        if any(duration <= 0 for duration in durations):
            raise SystemExit(f"Invalid frame duration in: {frames_csv}")
        folder = frames_csv.parent.parent
        sequences.append({
            "sequence_id": folder.name,
            "source_gif": f"uploads/gif-review/{folder.name}.gif",
            "frame_count": len(rows),
            "duration_ms": sum(durations),
            "width": int(rows[0]["width"]),
            "height": int(rows[0]["height"]),
            "frames_csv": str(frames_csv.relative_to(root)),
            "preview_mp4": str((folder / "source_preview.mp4").relative_to(root)),
            "contact_sheet": str((folder / "contact_sheet.jpg").relative_to(root)),
            "first_frame": rows[0]["frame"],
            "last_frame": rows[-1]["frame"],
        })

    if not sequences:
        raise SystemExit(f"No extracted GIF sequences found under {root}")

    manifest = {
        "format_version": 1,
        "sequence_count": len(sequences),
        "ordering": "lexicographic by source GIF filename",
        "sequences": sequences,
    }
    output = root / "manifest.json"
    output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {output}: {len(sequences)} independent sequences")


if __name__ == "__main__":
    main()
