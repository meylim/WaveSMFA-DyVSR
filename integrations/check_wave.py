"""Small offline check for the installed wheel and both official ONNX files."""
import os
import numpy as np
from wave_sr_local import Wave

def main():
    directory = os.environ["WAVE_MODEL_DIR"]
    rgb = np.full((17,23,3), 0.4, dtype=np.float32)
    moved = rgb.copy()
    moved[10:12,9:13] = 0.6
    for s in (2,4):
        model = Wave(directory, s)
        first, state = model.step(rgb)
        assert first.shape == (17*s,23*s,3) and state.shape == (1,96,9,12)
        second, _ = model.step(moved, state)
        assert np.isfinite(second).all() and not np.array_equal(first, second)
        reset, _ = model.step(rgb)
        np.testing.assert_allclose(reset, first, atol=1e-6)
        print(f"PASS {s}x, {first.shape}")

if __name__ == "__main__":
    main()
