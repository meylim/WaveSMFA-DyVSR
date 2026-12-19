"""Exercise the packaged GUI, both networks, and file I/O without a display."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep, monotonic
from engine import SAMPLE, export, av, Image


def run(win, app):
    assert win.path == SAMPLE and win.count == 96
    win.show()
    app.processEvents()
    win.seek.setValue(30)
    win.four.click()
    with TemporaryDirectory() as folder:
        root = Path(folder)
        src = root/'input.png'
        Image.fromarray(win.rgb).resize((49,33)).save(src)
        win.load(src)
        win.preview.click()
        deadline = monotonic()+60
        while win.job and monotonic() < deadline:
            app.processEvents()
            sleep(.01)
        assert win.view.after.width() == 196 and not win.grab().isNull()
        export(src, root/'out.png', 2)
        with Image.open(root/'out.png') as im:
            assert im.size == (98,66)
        try:
            export(src, src, 2)
        except FileExistsError:
            pass
        else:
            raise AssertionError('Overwrite protection')
        clip = root/'test.mkv'
        with av.open(str(clip),'w') as dst:
            stream = dst.add_stream('libx264', rate=12)
            stream.width, stream.height = 48,32
            for i in range(3):
                win.rgb[14:18,22:28] = i*120
                frame = av.VideoFrame.from_ndarray(win.rgb,format='rgb24').reformat(48,32)
                frame.pts = i
                for packet in stream.encode(frame):
                    dst.mux(packet)
            for packet in stream.encode():
                dst.mux(packet)
        target = root/'out.mkv'
        seen = []
        export(clip,target,2,seen.append,lambda: bool(seen))
        assert not target.exists() and seen == [1]
        export(clip,target,2)
        with av.open(str(target)) as result:
            assert [(f.width,f.height) for f in result.decode(video=0)] == [(96,64)]*3
    win.close()
