# Hero — slingshot animation

The numbered drawings are a 5×3 sheet, read left-to-right and top-to-bottom.

## Assets

- Source sheet: `1797658865921.jpg`
- Extracted drawings: `frames/frame_01.png` … `frames/frame_15.png`
- Animated contact preview: `slingshot_preview.gif`
- Target playback: 12 FPS

The 15 drawings represent key poses for preparing, aiming, releasing and reacting to the slingshot shot. At 12 FPS, one exposure per drawing is 1.25 seconds. Longer timing requires deliberate holds or additional drawings.

## Build a native OpenToonz scene

The documented headless API supports raster `Image` loading, `Level.setFrame`, `Scene.setCell`, `Scene.save` and rendering. The helper script `build_scene.py` places each PNG on a separate XSheet row at 12 FPS, saves a `.tnz` scene and renders a PNG sequence for inspection.

From the repository root, after building `toonz_headless` as described in the main README:

```bash
python characters/hero/animations/slingshot/build_scene.py
```

Or provide a custom binary:

```bash
python characters/hero/animations/slingshot/build_scene.py --binary /path/to/toonz_headless
```

Output is written to `build/slingshot/`. The helper requires the compiled headless binary; it has not yet been runtime-tested in this hosted repository environment.

## Important limitations

- These are 15 supplied raster key drawings, not 15 newly generated inbetweens.
- Automatic `Inbetween` in the documented API is for vector drawings with compatible stroke structures; it cannot safely tween arbitrary PNGs.
- Inspect crop edges and character consistency before treating the sequence as final animation.
