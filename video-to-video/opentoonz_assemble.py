#!/usr/bin/env python3
"""Assemble extracted GIF frames into native OpenToonz scenes and render them."""
from __future__ import annotations
import argparse, csv, json, os, subprocess
from pathlib import Path

def js_quote(value: str) -> str:
    return json.dumps(str(value), ensure_ascii=False)

def process(binary: Path, sequence: Path, output: Path, tick_ms: int) -> None:
    rows = list(csv.DictReader((sequence / "frames" / "frames.csv").open(encoding="utf-8")))
    if not rows:
        raise RuntimeError(f"No frames in {sequence}")
    width, height = int(rows[0]["width"]), int(rows[0]["height"])
    output.mkdir(parents=True, exist_ok=True)
    render_dir = output / "rendered"
    render_dir.mkdir(exist_ok=True)
    entries = []
    total_ticks = 0
    for row in rows:
        duration = int(row["duration_ms"])
        ticks = max(1, round(duration / tick_ms))
        entries.append((str((sequence / "frames" / row["frame"]).resolve()), ticks))
        total_ticks += ticks

    lines = [
        'print("TOONZ_IMPORT_START");',
        'var scene = new Scene();',
        f'scene.setCameraSize({width}, {height});',
        f'scene.setFrameRate({1000 // tick_ms});',
        f'var level = scene.newLevel("Raster", {js_quote(sequence.name + "_frames")});',
        'var row = 0;'
    ]
    frame_id = 1
    for image_path, ticks in entries:
        lines += [
            f'var img_{frame_id} = new Image();',
            f'img_{frame_id}.load({js_quote(image_path)});',
            f'level.setFrame({frame_id}, img_{frame_id});',
        ]
        for _ in range(ticks):
            lines.append(f'scene.setCell(row++, 0, level, {frame_id});')
        frame_id += 1
    lines += [
        f'scene.save({js_quote(str((output / (sequence.name + ".tnz")).resolve()))});',
        'print("TOONZ_SCENE_SAVED");',
        'var renderer = new Renderer(); renderer.threadCount = 1;',
        f'renderer.renderToFile(scene, {js_quote(str((render_dir / "frame..png").resolve()))}, 0, {total_ticks-1}, 1);',
        'print("TOONZ_RENDER_DONE");'
    ]
    payload = "\n".join([
        json.dumps({"jsonrpc":"2.0","id":1,"method":"eval","params":{"code":"\n".join(lines)}}),
        json.dumps({"jsonrpc":"2.0","id":2,"method":"quit","params":{}})
    ]) + "\n"
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    result = subprocess.run([str(binary)], input=payload, text=True, capture_output=True, env=env, timeout=3600)
    (output / "opentoonz.log").write_text(result.stdout + "\n--- STDERR ---\n" + result.stderr, encoding="utf-8")
    if result.returncode or "TOONZ_RENDER_DONE" not in result.stdout:
        raise RuntimeError(f"OpenToonz failed for {sequence.name}; see {output/'opentoonz.log'}")
    mp4 = output / f"{sequence.name}_opentoonz.mp4"
    subprocess.run(["ffmpeg","-y","-framerate",str(1000//tick_ms),"-i",str(render_dir/"frame.%04d.png"),
                    "-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-pix_fmt","yuv420p",
                    "-movflags","+faststart",str(mp4)],check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(f"OPENToonz_OK {sequence.name}: {len(rows)} source frames, {total_ticks} timeline ticks")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--binary",type=Path,required=True)
    p.add_argument("--tick-ms",type=int,default=10)
    a=p.parse_args()
    if a.tick_ms <= 0 or 1000 % a.tick_ms: raise SystemExit("--tick-ms must divide 1000")
    for sequence in sorted(x for x in a.root.iterdir() if x.is_dir()):
        if (sequence/"frames"/"frames.csv").is_file():
            process(a.binary,sequence,sequence/"opentoonz",a.tick_ms)

if __name__=="__main__": main()
