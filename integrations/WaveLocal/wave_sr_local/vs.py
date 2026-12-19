"""Seek-safe VapourSynth RGBS adapter using a bounded causal window."""
import os
import numpy as np
import vapoursynth as vs

from .runtime import Wave, check_size, cut


def upscale(clip, scale=2, history=1, directory=None):
    """Reconstruct each frame from at most history prior frames, independent of request order."""
    if clip.format is None or clip.format.id != vs.RGBS or not clip.width or not clip.height:
        raise ValueError("Convert to constant-size normalized planar RGBS first")
    if type(history) is not int or not 0 <= history <= 8:
        raise ValueError("history must be between 0 and 8")
    check_size(clip.height, clip.width, scale)
    root = directory or os.getenv("WAVE_MODEL_DIR")
    if not root:
        raise ValueError("Set WAVE_MODEL_DIR to the local directory of the Wave ONNX graphs")
    model = Wave(root, scale)
    # Only request upstream clips. Each callback has its own state, even on parallel seeks.
    k = min(history, clip.num_frames - 1)
    inputs = [clip[0] * d + clip[:-d] for d in range(k, 0, -1)] + [clip]
    dst = clip.std.BlankClip(width=clip.width*scale, height=clip.height*scale, keep=True)

    def render(n, f):
        output = f[0].copy()
        current = f[-1]
        for key in current.props:
            output.props[key] = current.props[key]
        previous = state = None
        for frame in f[1+max(0,k-n):]:
            rgb = np.stack([np.asarray(frame[p]) for p in range(3)], axis=-1)
            if frame.props.get("_SceneChangePrev", 0) or cut(previous, rgb):
                state = None
            result, state = model.step(rgb, state)
            previous = rgb
        for p in range(3):
            np.copyto(np.asarray(output[p]), result[:,:,p])
        return output

    return vs.core.std.ModifyFrame(clip=dst, clips=[dst,*inputs], selector=render)
