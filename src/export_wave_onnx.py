"""Rebuild portable FP32 graphs from the released Wave weights."""
import sys
from pathlib import Path

import numpy as np
import onnxruntime as rt
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from wave_image import load_model
from src.models.wavesmfa_dyvsr import WaveSMFARecurrentExportWrapper


def main():
    torch.manual_seed(7)
    model = load_model('cpu')
    x = torch.rand(1, 3, 96, 128)
    h = torch.zeros(1, 96, 48, 64)
    flag = torch.ones(1, 1, 1, 1)
    for scale in (2, 4):
        wrapper = WaveSMFARecurrentExportWrapper(model, scale).eval()
        path = HERE.parent / 'desktop' / f'wave{scale}.onnx'
        torch.onnx.export(wrapper, (x, h, flag), str(path), opset_version=17,
            input_names=['x','h','first'], output_names=['rgb','next_state'],
            dynamic_axes={'x':{2:'height',3:'width'}, 'h':{2:'half_h',3:'half_w'},
                          'rgb':{2:'out_h',3:'out_w'}, 'next_state':{2:'half_h',3:'half_w'}})
        session = rt.InferenceSession(str(path), providers=['CPUExecutionProvider'])
        state = torch.zeros(1,96,39,65)
        prev = state.numpy()
        with torch.no_grad():
            for first in (1,0):
                image = torch.rand(1,3,78,130)
                reset = flag * first
                ref, state = wrapper(image, state, reset)
                rgb, prev = session.run(None, {'x':image.numpy(),'h':prev,'first':reset.numpy()})
                print(scale,first,np.abs(rgb-ref.numpy()).mean())
                assert np.abs(rgb-ref.numpy()).mean() < 0.0001


if __name__ == '__main__':
    main()
