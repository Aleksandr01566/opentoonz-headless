#!/usr/bin/env python3
"""Build a native OpenToonz scene from numbered raster animation frames.

Requires a locally built toonz_headless binary from this repository.
The script does not synthesize drawings: it places each supplied PNG on its
own XSheet row at 12 FPS and asks the headless renderer to export a PNG preview.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=Path, default=Path("characters/hero/animations/slingshot/frames"))
    parser.add_argument("--out", type=Path, default=Path("build/slingshot"))
    parser.add_argument("--binary", type=Path, default=None)
    parser.add_argument("--fps", type=int, default=12)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    args = parser.parse_args()

    if args.fps < 1 or args.width < 1 or args.height < 1:
        parser.error("fps, width and height must be positive")
    frames = [args.frames / f"frame_{i:02d}.png" for i in range(1, 16)]
    missing = [str(p) for p in frames if not p.is_file()]
    if missing:
        raise SystemExit("Missing required frames:\n" + "\n".join(missing))

    binary = args.binary or Path(os.environ.get(
        "TOONZ_HEADLESS_BIN",
        "toonz/sources/build/bin/toonz_headless",
    ))
    if not binary.is_file():
        raise SystemExit(
            f"Headless binary not found: {binary}\n"
            "Build it with the repository instructions or pass --binary."
        )

    args.out.mkdir(parents=True, exist_ok=True)
    render_dir = args.out / "rendered"
    render_dir.mkdir(parents=True, exist_ok=True)
    scene_path = (args.out / "slingshot_scene.tnz").resolve()
    level_path = (args.out / "slingshot_level..png").resolve()

    frame_paths = json.dumps([str(p.resolve()) for p in frames])
    render_path = json.dumps(str(render_dir.resolve()))
    scene_file = json.dumps(str(scene_path))
    level_file = json.dumps(str(level_path))
    js = f"""
var framePaths = {frame_paths};
var renderDir = {render_path};
var scenePath = {scene_file};
var levelPath = {level_file};
var scene = new Scene();
scene.setFrameRate({args.fps});
scene.setCameraSize({args.width}, {args.height});
var level = scene.newLevel("Raster", "slingshot");
for (var i = 0; i < framePaths.length; i++) {{
    var img = new Image();
    img.load(framePaths[i]);
    level.setFrame(i + 1, img);
    scene.setCell(i, 0, level, i + 1);
}}
level.path = levelPath;
level.saveAs(levelPath);
scene.save(scenePath);
var renderer = new Renderer();
for (var j = 0; j < framePaths.length; j++) {{
    renderer.renderFrame(scene, j).save(
        renderDir + "/frame_" + ("0000" + (j + 1)).slice(-4) + ".png"
    );
}}
print("SCENE_OK frames=" + framePaths.length + " fps={args.fps} scene=" + scenePath);
"""
    request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eval", "params": {"code": js}})
    proc = subprocess.run(
        [str(binary.resolve())],
        input=request + "\n" + json.dumps({"jsonrpc": "2.0", "method": "quit", "params": {}}) + "\n",
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        cwd=Path.cwd(),
        check=False,
    )
    print(proc.stdout)
    if proc.returncode != 0 or "SCENE_OK" not in proc.stdout:
        raise SystemExit(f"OpenToonz headless scene build failed (exit {proc.returncode})")
    if not scene_path.is_file():
        raise SystemExit("Headless reported success, but the .tnz scene file was not created")
    rendered = list(render_dir.glob("frame_*.png"))
    if len(rendered) != len(frames):
        raise SystemExit(f"Expected {len(frames)} rendered PNGs, found {len(rendered)}")
    print(f"Created {scene_path} and {len(rendered)} rendered frames")


if __name__ == "__main__":
    main()
