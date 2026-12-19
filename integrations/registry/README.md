# Wave Local for ComfyUI

Place wave2.onnx and wave4.onnx from the [Wave model card](https://huggingface.co/Sajidla/WaveSMFA-DyVSR) in ComfyUI/models/wave or set WAVE_MODEL_DIR. Restart ComfyUI. The node validates the files and runs locally on CPU. Use an isolated environment to avoid conflicts with onnxruntime-gpu.

Open [image or video workflows](https://github.com/meylim/WaveSMFA-DyVSR/tree/main/integrations) or add Wave v1 under image/upscaling. Choose independent for images or sequence for ordered frames in one shot. State resets between batches. Keep output under 1 GiB per batch. The video example outputs silent clips.
