#!/usr/bin/env python3
"""Import GIF raster frames into native OpenToonz scenes and render via Renderer."""
from __future__ import annotations
import argparse, csv, json, os, subprocess
from pathlib import Path

def q(value: str) -> str:
    return json.dumps(str(value), ensure_ascii=False)

def process(binary: Path, sequence: Path, tick_ms: int) -> None:
    csv_path = sequence / "frames" / "frames.csv"
    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise RuntimeError(f"No frames in {csv_path}")
    width, height = int(rows[0]["width"]), int(rows[0]["height"])
    out = sequence / "opentoonz"
    render_dir = out / "rendered"
    render_dir.mkdir(parents=True, exist_ok=True)
    total_ticks = 0
    code = [
        'print("TOONZ_IMPORT_START");',
        'var scene = new Scene();',
        f'scene.setCameraSize({width}, {height});',
        f'scene.setFrameRate({1000 // tick_ms});',
        f'var level = scene.newLevel("Raster", {q(sequence.name + "_frames")});'
    ]
    for idx, row in enumerate(rows, 1):
        duration = int(row["duration_ms"])
        if duration <= 0:
            raise RuntimeError(f"Invalid frame duration in {csv_path}: {duration}")
        ticks = max(1, round(duration / tick_ms))
        image_path = (sequence / "frames" / row["frame"]).resolve()
        code += [
            f'var image_{idx} = new Image();',
            f'image_{idx}.load({q(str(image_path))});',
            f'level.setFrame({idx}, image_{idx});'
        ]
        for _ in range(ticks):
            code.append(f'scene.setCell({total_ticks}, 0, level, {idx});')
            total_ticks += 1
    scene_path = (out / f"{sequence.name}.tnz").resolve()
    code += [
        f'scene.save({q(str(scene_path))});',
        'print("TOONZ_SCENE_SAVED");',
        'var renderer = new Renderer(); renderer.threadCount = 1;'
    ]
    for frame in range(total_ticks):
        target = (render_dir / f"frame_{frame+1:06d}.png").resolve()
        code += [
            f'var rendered_{frame} = renderer.renderFrame(scene, {frame});',
            f'if (!rendered_{frame} || rendered_{frame}.type !== "Raster") throw new Error("Render failed at frame {frame}");',
            f'rendered_{frame}.save({q(str(target))});'
        ]
    code.append('print("TOONZ_RENDER_DONE");')
    # Keep the process interactive: wait for the ready handshake, then send eval.
    # Sending eval+quit in one pipe write can race Qt's stdin event loop on CI.
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    env.setdefault("TOONZROOT", str(Path(binary).resolve().parent.parent))
    proc = subprocess.Popen([str(binary)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, bufsize=1, env=env)
    stdout_lines: list[str] = []
    stderr_text = ""
    try:
        ready = proc.stdout.readline()
        stdout_lines.append(ready.rstrip())
        if '"method":"ready"' not in ready:
            raise RuntimeError(f"OpenToonz did not send ready handshake: {ready!r}")
        proc.stdin.write(json.dumps({"id": 1, "method": "eval", "params": {"code": "\\n".join(code)}}) + "\\n")
        proc.stdin.flush()
        response = ""
        while True:
            line = proc.stdout.readline()
            if not line:
                break
            stdout_lines.append(line.rstrip())
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if message.get("id") == 1:
                response = line
                break
        if not response:
            raise RuntimeError("OpenToonz closed without an eval response")
        proc.stdin.write(json.dumps({"id": 2, "method": "quit", "params": {}}) + "\\n")
        proc.stdin.flush()
        proc.stdin.close()
        proc.wait(timeout=60)
        stderr_text = proc.stderr.read()
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    log_text = "\\n".join(stdout_lines) + "\\n--- STDERR ---\\n" + stderr_text
    (out / "opentoonz.log").write_text(log_text, encoding="utf-8")
    if proc.returncode or "TOONZ_RENDER_DONE" not in log_text:
        raise RuntimeError(f"OpenToonz failed for {sequence.name}; log tail:\\n" + "\\n".join(log_text.splitlines()[-100:]))
    mp4 = out / f"{sequence.name}_opentoonz.mp4"
    subprocess.run([
        "ffmpeg","-y","-framerate",str(1000//tick_ms),
        "-i",str(render_dir/"frame_%06d.png"),
        "-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(mp4)
    ],check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(f"OPENToonz_OK {sequence.name}: {len(rows)} source frames, {total_ticks} timeline frames")

def main() -> None:
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--binary",type=Path,required=True)
    p.add_argument("--tick-ms",type=int,default=10)
    a=p.parse_args()
    if a.tick_ms <= 0 or 1000 % a.tick_ms:
        raise SystemExit("--tick-ms must divide 1000")
    sequences=sorted(x for x in a.root.iterdir() if x.is_dir() and (x/"frames"/"frames.csv").is_file())
    if not sequences:
        raise SystemExit("No extracted GIF sequences found")
    for sequence in sequences:
        process(a.binary, sequence, a.tick_ms)

if __name__=="__main__":
    main()
