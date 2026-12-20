"""ComfyUI adapter. No downloads or file paths supplied by workflows."""
from pathlib import Path

import folder_paths
import torch
from comfy.model_management import throw_exception_if_processing_interrupted

from .wave_sr_local.runtime import Wave, check_size, cut


class WaveLocal:
    CATEGORY = "image/upscaling"
    FUNCTION = "upscale"
    RETURN_TYPES = ("IMAGE",)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "images": ("IMAGE",),
            "scale": (["2x", "4x"],),
            "mode": (["independent", "sequence"],),
        }}

    def upscale(self, images, scale, mode):
        if scale not in ("2x","4x") or mode not in ("independent","sequence"):
            raise ValueError("Invalid Wave settings")
        if images.ndim != 4 or images.shape[3] != 3 or not images.shape[0]:
            raise ValueError("Wave expects one or more RGB images")
        n, h, w, _ = images.shape
        s = int(scale[0])
        check_size(h, w, s)
        if n*h*w*s*s*12 > 1024**3:
            raise ValueError("Over 1 GiB of output. Split into shorter batches at shot boundaries.")
        directory = Path(folder_paths.models_dir) / "wave"
        if "wave" in folder_paths.folder_names_and_paths:
            for root in folder_paths.get_folder_paths("wave"):
                if (Path(root) / f"wave{s}.onnx").is_file():
                    directory = Path(root)
                    break
        model = Wave(directory, s)
        out = torch.empty((n,h*s,w*s,3), dtype=torch.float32, device="cpu")
        previous = state = None
        for i, frame in enumerate(images):
            throw_exception_if_processing_interrupted()
            rgb = frame.detach().to(device="cpu", dtype=torch.float32).numpy()
            if mode == "independent" or cut(previous, rgb):
                state = None
            y, state = model.step(rgb, state)
            out[i].copy_(torch.from_numpy(y))
            previous = rgb
        return (out,)


NODE_CLASS_MAPPINGS = {"WaveLocalUpscale": WaveLocal}
NODE_DISPLAY_NAME_MAPPINGS = {"WaveLocalUpscale": "Wave v1 · Upscale (local CPU)"}
