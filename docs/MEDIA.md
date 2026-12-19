# Media attribution

[Sol Levante (2020)](https://opencontent.netflix.com/), Netflix and Production I.G. Source material from Netflix Open Content, under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).

All demos use excerpts from the SDR UHD 24 fps master. The 540p input uses a 5×5 Gaussian blur (σ 1.1), area downsampling and JPEG quality 65. The new 1080p input uses area downsampling alone. Colors have no additional artistic grade.

### Interactive player and posters

The opening still shows frame 57 (zero-based) of the Wave 540p → 4K stream. Playback starts at frame zero. The custom player serves six silent H.264 encodes of the same four excerpts, each eight seconds at 24 fps. Switch between 540p and 1080p sources, bicubic enlargement to UHD, and the matching Wave head. The inputs use their native dimensions. Wave and bicubic use 3840×2160. Streams are compressed for playback, so use the lossless stills when comparing fine detail. The linked posters combine crops from Sky and Forest with lettering. Wide WebP images are resized previews. All stills and video excerpts follow the attribution above.

### Native players

The 24-second GitHub player and the Pages player use a 1280×720 H.264 preview with new labels over the full-frame comparison. Each eight-second wipe shows one detail at 75 seconds. The 540p and 1080p inputs are enlarged with bicubic interpolation, then compared with the corresponding Wave result. Moving the playback position changes the visible portion of each image. These compressed previews are for viewing only. Use the lossless frames for close inspection.

### Full-frame set

- **wave-full-frame.mp4** shows each two-second scene three times in sequence, labeled Bicubic, Wave ×4 and Wave ×2. All 576 frames are 3840×2160 at 24 fps. **full.webp** previews the Sky and Light sequences at 10 fps.
- **bicubic-540p.mp4**, **wave-540p-x4.mp4** and **wave-1080p-x2.mp4** are independent 4K videos without text. They each show Sky, Forest, Light and Iris in the same order, starting at 74.5, 44.5, 54.5 and 179.5 seconds of the master.
- **wave-input-x2.mp4** presents the 1080p input and 4K result scaled down to fit side by side. **wave-detail-x2.mp4** places the magnified input next to a native output crop.
- **views/** contains stills for the interactive viewer. Each full image is a lossless WebP of the decoded RGB input, processed output or reference at 75 s or 45 s. Files prefixed with `mini-` are small previews. The viewer scales images to fit the display.

### Detail comparisons

- **wave-input-x4.mp4** and **wave-input-x4.webp** show 540p input enlarged by nearest-neighbor sampling next to the Wave 4× output. The MP4 uses two matching 960×832 regions.
- **wave-sol-levante.mp4** and **demo.webp** show bicubic interpolation, Real-ESRGAN Anime 6B and Wave. The comparison PNGs show the same three methods. Reference PNGs are crops from the original master.

The videos use silent H.264. The detail previews are resized and sampled at 12 fps.

The media remain available under CC BY 4.0. Preserve this attribution when sharing them. No endorsement by Netflix, Production I.G or the Real-ESRGAN authors is implied. Real-ESRGAN weights are available from the [upstream repository](https://github.com/xinntao/Real-ESRGAN) and are excluded from this package.

### Wave Desktop

The sample is a silent 320×180, 12 fps adaptation of the four 540p input excerpts. The PNG is a frame from that sample. The 1.3 demo imports a local copy of the clip, selects twelve frames, crops and exports at 4×. It records the desktop interface with scripted controls and a pointer overlay. File dialogs and inference waits are omitted. The same Sol Levante attribution and CC BY 4.0 terms apply to the footage.
