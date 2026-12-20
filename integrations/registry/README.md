# Wave Local for ComfyUI

Place wave2.onnx and wave4.onnx from the [Wave model card](https://huggingface.co/Sajidla/WaveSMFA-DyVSR) in ComfyUI/models/wave. Restart ComfyUI. The node validates the files and runs locally on CPU. Use an isolated environment to avoid conflicts with onnxruntime-gpu.

Starting with 0.2.2, migrate any WAVE_MODEL_DIR override to a wave entry in ComfyUI's extra_model_paths.yaml. Registered wave folders are searched in order before models/wave. The first matching graph must pass SHA-256 verification.

Open [image or video workflows](https://github.com/meylim/WaveSMFA-DyVSR/tree/main/integrations) or add Wave v1 under image/upscaling. Choose independent for images or sequence for ordered frames in one shot. State resets between batches. Keep output under 1 GiB per batch. The video example outputs silent clips.
