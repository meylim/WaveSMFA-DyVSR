# Wave Desktop

Open the extracted folder and launch **Wave/Wave.exe** on Windows, **Wave.app** on macOS, or **./Wave/Wave** on Linux x64 (Ubuntu 22.04 or newer with Qt's X11 dependencies including libxcb-cursor0). Packages have no verified publisher signature or Apple notarization. Only run software from a source you trust.

1. Start with **Try sample**, or drag a local image or video onto the window.
2. Select **2×** or **4×**. For 4K output choose 2× with 1080p or 4× with 540p.
3. Pick a frame, click **Compare frame**, and drag the divider. The left side shows the input scaled to fit. The right side uses Wave on one frame.
4. Choose **Export** and a new filename. The full video uses temporal state and processes every frame, including small mouth movements. Cancel stops after the current frame.

All processing runs locally on CPU. Long videos and HD inputs can take considerable time and memory. Try the included eight-second clip first. Maximum output is 8,847,360 pixels and 8192 per side. Minimum input is 8×8.

Use SDR media. PNG, JPEG, BMP, TIFF and WebP export as opaque 8-bit RGB PNG (first image only). MP4, MOV, M4V, AVI, MKV and WebM export as H.264 MKV with compatible source audio copied. Codec support varies. Subtitles, HDR, alpha, rotation and color profile metadata are not preserved. The timeline is approximate for variable frame rates.

## Build locally

From desktop/ in a clean Python 3.12 environment run

```sh
python -m pip install -r requirements.txt
python app.py --self-test
python app.py
python build.py
```

The build also tests the packaged executable. Both FP32 ONNX graphs come from the Wave v1 weights. See [export.py](export.py) for conversion. See [NOTICES.txt](NOTICES.txt) for licenses and sample credits.
