"""Local SDR image and video inference. A single worker owns its recurrent state."""
from fractions import Fraction
import os
from pathlib import Path
import tempfile

import av
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / 'Sol-Levante.mp4'
IMAGES = {'.png', '.jpeg', '.jpg', '.webp', '.bmp', '.tiff', '.tif'}
VIDEOS = {'.mov', '.mp4', '.mkv', '.m4v', '.avi', '.webm'}


def still(path):
    return path.suffix.lower() in IMAGES


def inspect(path):
    if not path.is_file():
        raise ValueError('Choose a local file.')
    if still(path):
        with Image.open(path) as src:
            return np.array(ImageOps.exif_transpose(src).convert('RGB')), 1
    if path.suffix.lower() not in VIDEOS:
        raise ValueError('Choose a PNG, JPEG, WebP, TIFF, BMP, MP4, MOV, MKV, AVI or WebM.')
    with av.open(str(path), options={'protocol_whitelist':'file'}) as container:
        if not container.streams.video:
            raise ValueError('No video track found.')
        stream = container.streams.video[0]
        frame = next(container.decode(stream), None)
        if frame is None:
            raise ValueError('Video has no decodable frames.')
        count = stream.frames or round((container.duration or 0) / av.time_base * (stream.average_rate or 24))
        return frame.to_ndarray(format='rgb24'), max(1, count)


class Wave:
    def __init__(self, scale):
        if scale not in (2, 4):
            raise ValueError('Choose 2× or 4×.')
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = min(8, max(1, (os.cpu_count() or 2) // 2))
        opts.enable_cpu_mem_arena = False
        opts.enable_mem_pattern = False
        self.net = ort.InferenceSession(str(ROOT / f'wave{scale}.onnx'), opts,
                                        providers=['CPUExecutionProvider'])
        self.state = self.previous = None
        self.flag = np.zeros((1,1,1,1), dtype=np.float32)
        self.scale = scale

    def __call__(self, rgb):
        h, w = rgb.shape[:2]
        if min(h,w) < 8 or max(w,h) * self.scale > 8192 or w*h*self.scale**2 > 4096*2160:
            raise ValueError('Choose an input at least 8×8 with output up to 8.85 megapixels. Try 2× for HD.')
        if self.previous is not None and rgb.shape != self.previous.shape:
            raise ValueError('Resolution changed during playback.')
        self.flag.fill(self.state is None)
        if self.previous is not None:
            # Scene detection only. Every frame runs, including subtle lip movements.
            diff = np.subtract(rgb[::4,::4], self.previous[::4,::4], dtype=np.int16)
            np.abs(diff, out=diff)
            self.flag.fill(diff.mean() > 0.18 * 255)
        self.previous = rgb
        if w % 2 or h % 2:
            rgb = np.pad(rgb, ((0,h%2),(0,w%2),(0,0)), mode='edge')
        if self.state is None:
            self.state = np.zeros((1,96,(h+1)//2,(w+1)//2), dtype=np.float32)
        x = np.ascontiguousarray(rgb.transpose(2,0,1)[None], dtype=np.float32)
        x *= 1/255
        y, self.state = self.net.run(None, {'x':x, 'h':self.state, 'first':self.flag})
        y = y[0,:,:h*self.scale,:w*self.scale]
        y *= 255
        np.rint(y, out=y)
        return np.ascontiguousarray(y.transpose(1,2,0), dtype=np.uint8)


def cropped(rgb, box):
    if box is None:
        return rgb
    x, y, w, h = box
    if x < 0 or y < 0 or w < 8 or h < 8 or x+w > rgb.shape[1] or y+h > rgb.shape[0]:
        raise ValueError('Choose a crop of at least 8 × 8 pixels inside the frame.')
    return rgb[y:y+h, x:x+w]


def video(path, tmp, model, progress, cancelled, box, start, end):

    with av.open(str(path), options={'protocol_whitelist':'file'}) as src, av.open(str(tmp), 'w', format='matroska') as dst:
        v = src.streams.video[0]
        rate = v.average_rate or Fraction(24,1)
        out = dst.add_stream('libx264', rate=rate)
        w, h = box[2:] if box else (v.width, v.height)
        out.width, out.height = w * model.scale, h * model.scale
        origin = (v.start_time or 0) * v.time_base
        begin = origin + start/rate if start or end is not None else None
        stop = origin + end/rate if end is not None else None
        if start:
            src.seek(int(begin / v.time_base), stream=v)
        out.pix_fmt = 'yuv420p'
        out.codec_context.time_base = Fraction(1, 90000)
        out.options = {'crf':'16','preset':'fast','threads':'3'}
        audio = {a.index:dst.add_stream_from_template(a) for a in src.streams.audio}
        count = decoded = 0
        video_done = False
        pending = set(audio)
        for packet in src.demux(v, *src.streams.audio):
            if cancelled():
                return
            if video_done and not pending:
                break
            if packet.stream.index in audio:
                if packet.dts is not None:
                    if begin is not None:
                        shift = round(begin / packet.time_base)
                        if packet.dts < shift:
                            continue
                        if stop is not None and packet.dts >= round(stop / packet.time_base):
                            pending.discard(packet.stream.index)
                            continue
                        packet.dts -= shift
                        if packet.pts is not None:
                            packet.pts -= shift
                    packet.stream = audio[packet.stream.index]
                    dst.mux(packet)
                continue
            if video_done:
                continue
            for frame in packet.decode():
                if cancelled():
                    return
                pts = frame.pts if frame.pts is not None else decoded
                base = frame.time_base if frame.pts is not None else 1/rate
                decoded += 1
                if begin is not None:
                    if frame.pts is None:
                        raise ValueError('Trimming requires video timestamps.')
                    if pts < round(begin / base):
                        continue
                    if stop is not None and pts >= round(stop / base):
                        video_done = True
                        break
                    pts -= round(begin / base)
                result = model(cropped(frame.to_ndarray(format='rgb24'), box))
                encoded = av.VideoFrame.from_ndarray(result, format='rgb24')
                encoded.pts = pts
                encoded.time_base = base
                for p in out.encode(encoded):
                    dst.mux(p)
                count += 1
                progress(count)
        if not count:
            raise ValueError('No frames decoded.')
        for packet in out.encode():
            dst.mux(packet)


def export(path, target, scale, progress=lambda n: None, cancelled=lambda: False, *, box=None, start=0, end=None):
    if target.exists():
        raise FileExistsError('Choose a new file name. Existing files are kept intact.')
    model = Wave(scale)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix='.wave-') as folder:
        tmp = Path(folder) / target.name
        if still(path):
            Image.fromarray(model(cropped(inspect(path)[0], box))).save(tmp, format='PNG')
            progress(1)
        else:
            video(path, tmp, model, progress, cancelled, box, start, end)
        if cancelled():
            return
        # Publish only a complete file, with an exclusive destination.
        try:
            os.link(tmp, target)
        except FileExistsError:
            raise
        except OSError:
            import shutil
            with tmp.open('rb') as source, target.open('xb') as dest:
                try:
                    shutil.copyfileobj(source, dest, length=1024*1024)
                except BaseException:
                    dest.close()
                    target.unlink(missing_ok=True)
                    raise
