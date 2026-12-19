"""Exercise the packaged GUI, both networks, and file I/O without a display."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep, monotonic
from engine import SAMPLE, export, av, Image


def run(win, app):
    assert win.path is None and win.editor.isHidden()
    win.show()
    app.processEvents()
    assert not win.home.art.isNull() and not win.windowIcon().pixmap(48,48).isNull()
    assert not win.grab().isNull()
    win.motion_button.setChecked(True)
    for mode, count in [('idle',144),('work',72)]:
        win.motion.start(mode)
        for _ in range(count):
            win.motion.tick()
        assert win.motion.mode == mode and win.motion.timer.isActive()
    assert not win.worker_art.pixmap().isNull()
    win.sample.click()
    assert not win.motion.timer.isActive()
    assert win.path == SAMPLE and win.count == 96
    win.seek.setValue(30)
    win.mark_in.click()
    win.seek.setValue(34)
    win.mark_out.click()
    assert (win.start,win.end) == (30,35)
    win.play.click()
    assert win.seek.value() == 30
    win.pause()
    win.apply_crop((4,6,40,32))
    win.four.click()
    with TemporaryDirectory() as folder:
        root = Path(folder)
        src = root/'input.png'
        Image.fromarray(win.rgb).resize((49,33)).save(src)
        win.load(src)
        assert win.box is None and win.start == 0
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
        target = root/'edit.mkv'
        export(SAMPLE,target,2,box=(4,6,40,32),start=30,end=35)
        with av.open(str(target)) as result:
            frames = [(f.width,f.height,f.time) for f in result.decode(video=0)]
            assert len(frames) == 5 and frames[0] == (80,64,0)
    win.close()
