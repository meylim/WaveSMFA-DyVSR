# Wave Desktop

[Download for Windows, Linux or macOS](https://github.com/meylim/WaveSMFA-DyVSR/releases/tag/desktop-v1.3.0)

![Nox on the local import screen](https://raw.githubusercontent.com/meylim/WaveSMFA-DyVSR/main/assets/desktop-home.png)

Nox blinks on the welcome screen and flaps her wings during preview and export. **Animate Nox** toggles motion and remembers your preference. The animation never appears in your exported footage.

Open the extracted folder and launch **Wave/Wave.exe** on Windows, **Wave.app** on macOS, or **./Wave/Wave** on Linux x64 (Ubuntu 22.04 or newer with Qt's X11 dependencies including libxcb-cursor0). Packages have no verified publisher signature or Apple notarization. Only run software from a source you trust.

1. Drop a video or image onto the window, or click **Choose a file**. **Try sample** opens the optional eight-second clip.
2. Scrub or use the arrow keys on the timeline. **Set start** and **Set end** include both marked frames. **Play** previews the selected input without sound. **Full clip** clears the trim.
3. Choose **Crop** and drag over the region to keep. Release to apply the same crop to every frame. **Reset crop** restores the original framing.
4. Choose **2×** or **4×** and check the output dimensions. For 4K output choose 2× with 1080p or 4× with 540p. **Compare frame** lets you drag a divider between the input and a single-frame Wave preview.
5. Choose **Export** and a new filename. The full video uses temporal state and processes every frame, including small mouth movements. Cancel stops after the current frame.

![Drag to crop the selected clip](https://raw.githubusercontent.com/meylim/WaveSMFA-DyVSR/main/assets/desktop-crop.png)

Footage from [Sol Levante](https://github.com/meylim/WaveSMFA-DyVSR/blob/main/docs/MEDIA.md), Netflix and Production I.G, CC BY 4.0.

All processing runs locally on CPU. Long videos and HD inputs can take considerable time and memory. Try the included eight-second clip first. Maximum output is 8,847,360 pixels and 8192 per side. Minimum input is 8×8.

Use SDR media. PNG, JPEG, BMP, TIFF and WebP export as opaque 8-bit RGB PNG (first image only). MP4, MOV, M4V, AVI, MKV and WebM export as H.264 MKV with compatible source audio copied. Codec support varies. Subtitles, HDR, alpha, rotation and color profile metadata are not preserved. Audio cuts follow packet boundaries. The timeline is approximate for variable frame rates.

## Build locally

From desktop/ in a clean Python 3.12 environment run

```sh
python -m pip install -r requirements.txt
python app.py --self-test
python app.py
python build.py
```

The build also tests the packaged executable. Both FP32 ONNX graphs come from the Wave v1 weights. See [export.py](export.py) for conversion. See [NOTICES.txt](NOTICES.txt) for licenses and sample credits.
