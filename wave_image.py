"""Run one RGB image with the public Wave checkpoint."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
import torch

from src.models.wavesmfa_dyvsr import WaveSMFADyVSR

WEIGHTS = Path(__file__).parent / "weights" / "wave.pth"


def load_model(device):
    model = WaveSMFADyVSR(dim=96, num_blocks=12, plk_kernel=13, head_type="dysample")
    model.load_state_dict(torch.load(WEIGHTS, map_location="cpu", weights_only=True))
    model.eval()
    model.switch_to_deploy()
    return model.to(device)


@torch.inference_mode()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scale", type=int, choices=[2, 4], default=2)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output file")
    with Image.open(args.input) as img:
        rgb = np.array(ImageOps.exif_transpose(img).convert("RGB"))
    model = load_model(args.device)
    x = torch.from_numpy(rgb).permute(2, 0, 1)[None].to(args.device, torch.float32).div_(255)
    y, _ = model(x, scale=args.scale)
    result = y[0].clamp_(0, 1).mul_(255).round_().byte().permute(1, 2, 0).cpu().numpy()
    args.output.parent.mkdir(exist_ok=True, parents=True)
    Image.fromarray(result).save(args.output)


if __name__ == "__main__":
    main()
