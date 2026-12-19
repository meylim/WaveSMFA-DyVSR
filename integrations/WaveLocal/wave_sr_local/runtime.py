"""CPU inference. Every sequence owns its state. No model downloads."""
import hashlib
import os
from pathlib import Path

import numpy as np
import onnxruntime as ort

HASHES = {
    2: "4f5b365d0dd01a24c83ee7ece4ac2346f97304b93f46a6988d6dd985b6f95db0",
    4: "c63ebf4630e993fd6ed2ec30ed29ddf0b5129280d620f4b2ad4842df76abea08",
}


def check_size(h, w, scale):
    if scale not in HASHES or min(h, w) < 8 or max(w, h)*scale > 8192 or h*w*scale**2 > 4096*2160:
        raise ValueError("Expected 2x or 4x, input >= 8x8, output <= 8.85 MP and <= 8192 per side")


class Wave:
    @classmethod
    def from_pretrained(cls, scale=2, *, local_files_only=False):
        """Fetch just the selected graph from the official, pinned Hub snapshot."""
        if scale not in HASHES:
            raise ValueError("Wave requires 2x or 4x")
        from huggingface_hub import hf_hub_download
        path = hf_hub_download(
            repo_id="Sajidla/WaveSMFA-DyVSR", filename=f"wave{scale}.onnx",
            revision="1906bd7ed71c660e682a405ffce401776f13a313",
            local_files_only=local_files_only, token=False,
        )
        return cls(Path(path).parent, scale)

    def __init__(self, directory, scale=2):
        if scale not in HASHES:
            raise ValueError("Wave requires 2x or 4x")
        path = Path(directory) / f"wave{scale}.onnx"
        if not path.is_file():
            raise FileNotFoundError(f"Place the official {path.name} in {directory} or set WAVE_MODEL_DIR")
        graph = path.read_bytes()
        if hashlib.sha256(graph).hexdigest() != HASHES[scale]:
            raise ValueError(f"{path.name} does not match the Wave Desktop 1.3.0 graph")
        options = ort.SessionOptions()
        options.intra_op_num_threads = min(8, max(1, (os.cpu_count() or 2)//2))
        options.enable_cpu_mem_arena = False
        options.enable_mem_pattern = False
        self.net = ort.InferenceSession(graph, options, providers=["CPUExecutionProvider"])
        self.scale = scale

    def step(self, rgb, state=None):
        """One normalized HWC frame. Use None for the first frame of each shot."""
        if rgb.ndim != 3 or rgb.shape[2] != 3 or rgb.dtype != np.float32:
            raise ValueError("Expected float32 RGB [height,width,3]")
        h, w, _ = rgb.shape
        check_size(h, w, self.scale)
        if not (0 <= rgb.min() and rgb.max() <= 1):
            raise ValueError("Expected finite normalized SDR RGB in [0,1]")
        shape = (1, 96, (h+1)//2, (w+1)//2)
        first = state is None
        if first:
            state = np.zeros(shape, np.float32)
        elif state.shape != shape or state.dtype != np.float32:
            raise ValueError("Reset state when the frame shape changes")
        if h % 2 or w % 2:
            rgb = np.pad(rgb, ((0,h%2),(0,w%2),(0,0)), mode="edge")
        x = np.ascontiguousarray(rgb.transpose(2,0,1)[None])
        y, state = self.net.run(["rgb","next_state"], {
            "x": x, "h": state, "first": np.full((1,1,1,1), first, np.float32)})
        out = y[0, :, :h*self.scale, :w*self.scale].transpose(1,2,0)
        np.clip(out, 0, 1, out=out)
        return out, state


def cut(previous, current):
    return previous is not None and np.abs(current[::4,::4] - previous[::4,::4]).mean() > 0.18
