# Sketch / cartoon GIF → realistic video (free local workflow)

This folder documents a **local, open-source** workflow. It does not use a paid online video service.

## What this can do

- Extract every frame from an animated GIF without treating the GIF as a single still.
- Prepare the sequence for a video-to-video workflow.
- Use ComfyUI + AnimateDiff-Lightning + ControlNet to transform the look while guiding the result with the original motion/structure.
- Assemble and inspect the resulting video.

## Important limits

- The software and model weights are free to download, but running them locally is not automatically easy or fast.
- Diffusion video generation normally needs a reasonably capable NVIDIA GPU and substantial VRAM. CPU-only rendering is generally impractically slow for this workflow.
- A line-art ControlNet can help preserve outlines and composition, but it does not guarantee an exact identity or perfect frame-to-frame consistency. Expect to test settings and review the result.
- The example AnimateDiff-Lightning video-to-video workflow uses OpenPose guidance. For a hand-drawn sketch, use a compatible **Lineart** ControlNet instead (or combine structural guides only if the workflow supports it).
- Do not upload private face videos to a public repository. This repository/branch may be publicly visible; use a private repo or local folder for personal footage.

## Suggested pipeline

1. Run `prepare_gif.py` on the source GIF.
2. Inspect the extracted frames and the generated `frames.csv` (frame timing).
3. Import the frame sequence into ComfyUI using VideoHelperSuite.
4. Use a compatible SD 1.5 checkpoint, AnimateDiff-Lightning, and a Lineart ControlNet model.
5. Keep denoise/strength conservative at first: too much transformation changes the face, objects and motion.
6. Render a short test, inspect for flicker/identity drift, then process longer clips.
7. Assemble the output and optionally upscale only after the motion/style conversion is acceptable.

## References

- [AnimateDiff-Lightning video-to-video instructions](https://huggingface.co/ByteDance/AnimateDiff-Lightning)
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI)
- [AnimateDiff official repository](https://github.com/guoyww/AnimateDiff)
- [Diffusers AnimateDiff video-to-video + ControlNet documentation](https://huggingface.co/docs/diffusers/api/pipelines/animatediff)

## Prepare a GIF

Install Pillow:

```bash
python -m pip install Pillow
```

Extract all frames:

```bash
python prepare_gif.py path/to/source.gif --out work/source
```

The script writes `frame_000001.png`, ... and `frames.csv` with the original per-frame delays. It does not invent intermediate frames or alter the source animation.
