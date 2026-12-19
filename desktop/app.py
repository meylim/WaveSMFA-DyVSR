"""Wave Desktop — standalone local inference."""
import os
import sys
from pathlib import Path
from PySide6.QtCore import Qt, QThread, Signal, QRect, QUrl, QTimer, QSettings
from PySide6.QtGui import QPainter, QImage, QColor, QFont, QDesktopServices, QIcon
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QPushButton, QFrame,
    QVBoxLayout, QHBoxLayout, QFileDialog, QProgressBar, QMessageBox, QSlider)
from PySide6.QtGui import QPixmap, QLinearGradient, QPainterPath
from engine import cropped, Wave, ROOT, SAMPLE, inspect, still, export, av

INK = '#090f20'
PAPER = '#fff0d9'
GOLD = '#ffbe59'


def image(rgb, box=None):
    h, w = rgb.shape[:2]
    frame = QImage(rgb.data, w, h, rgb.strides[0], QImage.Format_RGB888)
    return frame.copy(*box) if box else frame.copy()


class Motion:
    """Stream only the current mascot pose. Never touch the inference queue."""
    def __init__(self, window):
        self.window = window
        self.timer = QTimer(window)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.tick)
        self.clip = self.frames = self.mode = None

    def stop(self):
        self.timer.stop()
        self.frames = self.mode = None
        if self.clip is not None:
            self.clip.close()
            self.clip = None

    def start(self, mode):
        self.stop()
        if not mode or not self.window.motion_button.isChecked():
            return
        folder = ROOT if getattr(sys,'frozen',False) else ROOT.parent/'docs/views'
        try:
            self.clip = av.open(str(folder/f'nox-{mode}.mp4'))
            self.clip.streams.video[0].thread_count = 1
            self.frames = self.clip.decode(video=0)
            self.mode = mode
            self.timer.start(42)
            self.tick()
        except Exception:
            self.stop()

    def tick(self):
        if not self.mode or self.window.isMinimized() or not self.window.isVisible():
            return
        try:
            frame = next(self.frames,None)
            if frame is None:
                self.clip.seek(0)
                self.frames = self.clip.decode(video=0)
                frame = next(self.frames)
            if self.mode == 'work':
                frame = frame.reformat(192,240,format='rgb24')
            pix = QPixmap.fromImage(image(frame.to_ndarray(format='rgb24')))
            if self.mode == 'idle':
                self.window.home.art = pix
                self.window.home.update()
            else:
                self.window.worker_art.setPixmap(pix.scaled(88,110,Qt.KeepAspectRatio,Qt.SmoothTransformation))
        except Exception:
            self.stop()


class Welcome(QWidget):
    """Keep Nox beside the controls, with a continuous twilight backdrop."""
    def __init__(self):
        super().__init__()
        self.art = QPixmap(str(ROOT/'nox.png'))
        self.setMinimumSize(720, 390)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(self.rect(), 22, 22)
        p.setClipPath(path)
        p.fillRect(self.rect(), QColor('#141f43'))
        size = self.art.size().scaled(int(self.width()*.5),self.height(),Qt.KeepAspectRatio)
        rect = QRect(self.width()-size.width()-max(0,(self.width()-850)//5), (self.height()-size.height())//2,
                     size.width(), size.height())
        p.drawPixmap(rect,self.art)
        for start,end in [(rect.left(),rect.left()+size.width()*.25),
                          (rect.right(),rect.right()-size.width()*.14)]:
            fade = QLinearGradient(start,0,end,0)
            fade.setColorAt(0,QColor('#141f43'))
            fade.setColorAt(1,QColor(20,31,67,0))
            p.fillRect(rect,fade)
        for start,end in [(rect.top(),rect.top()+size.height()*.055),
                          (rect.bottom(),rect.bottom()-size.height()*.12)]:
            fade = QLinearGradient(0,start,0,end)
            fade.setColorAt(0,QColor('#141f43'))
            fade.setColorAt(1,QColor(20,31,67,0))
            p.fillRect(rect,fade)
        p.end()


class Canvas(QWidget):
    selected = Signal(tuple)
    cutting = False
    anchor = None
    region = QRect()

    def __init__(self):
        super().__init__()
        self.before = self.after = None
        self.fraction = 0.50
        self.setMinimumSize(400, 290)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(INK))
        if self.before is None:
            return
        size = self.before.size().scaled(self.size(), Qt.KeepAspectRatio)
        r = QRect(0, 0, size.width(), size.height())
        r.moveCenter(self.rect().center())
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        self.bounds = r
        p.drawImage(r, self.before)
        if self.cutting:
            if not self.region.isEmpty():
                p.fillRect(r, QColor(22,10,27,145))
                p.setClipRect(self.region)
                p.drawImage(r, self.before)
                p.setClipping(False)
                p.setPen(QColor(GOLD))
                p.drawRect(self.region.adjusted(0,0,-1,-1))
            p.end()
            return
        p.setFont(QFont('Arial', 10, QFont.Bold))
        def tag(x, text, color):
            box = QRect(x, r.top()+14, 92, 28)
            p.fillRect(box, QColor(color))
            p.setPen(QColor(INK))
            p.drawText(box, Qt.AlignCenter, text)
        if self.after is not None:
            x = r.left() + round(self.fraction*r.width())
            p.save()
            p.setClipRect(QRect(x, r.top(), r.right()-x+1, r.height()))
            p.drawImage(r, self.after)
            p.restore()
            if self.fraction < .86:
                tag(r.right()-107, 'WAVE  ×' + str(round(self.after.width()/self.before.width())), GOLD)
            p.fillRect(x-1, r.top(), 3, r.height(), QColor(PAPER))
            p.setPen(QColor(INK))
            p.setBrush(QColor(GOLD))
            p.drawEllipse(x-18, r.center().y()-18, 36, 36)
            p.drawText(QRect(x-18, r.center().y()-18, 36, 36), Qt.AlignCenter, '◀ ▶')
        if self.after is None or self.fraction > .14:
            tag(r.left()+14, 'INPUT', PAPER)
        p.end()

    def mouseReleaseEvent(self, e):
        if not self.cutting or self.anchor is None:
            return
        self.anchor = None
        r = self.bounds
        a = self.region
        sx, sy = self.before.width()/r.width(), self.before.height()/r.height()
        x, y = round((a.x()-r.x())*sx), round((a.y()-r.y())*sy)
        w = round((a.right()+1-r.x())*sx)-x
        h = round((a.bottom()+1-r.y())*sy)-y
        if min(w,h) >= 8:
            self.selected.emit((x,y,w,h))

    def mousePressEvent(self, e):
        if self.cutting:
            pos = e.position().toPoint()
            if self.anchor is None:
                self.anchor = pos
            self.region = QRect(self.anchor,pos).normalized().intersected(self.bounds)
            self.update()
            return
        if self.after is not None:
            width = self.before.size().scaled(self.size(), Qt.KeepAspectRatio).width()
            self.fraction = min(1., max(0., .5+(e.position().x()-self.width()/2)/width))
            self.update()

    mouseMoveEvent = mousePressEvent


class Job(QThread):
    progress = Signal(int)

    def __init__(self, path, scale, rgb, target, edits):
        super().__init__()
        self.path, self.scale, self.rgb, self.target = path, scale, rgb, target
        self.edits = edits
        self.error = self.result = None
        self.cancelled = False

    def run(self):
        try:
            if self.target is None:
                self.result = Wave(self.scale)(self.rgb)
            else:
                export(self.path, self.target, self.scale, self.progress.emit,
                       self.isInterruptionRequested, **self.edits)
            self.cancelled = self.isInterruptionRequested()
        except Exception as exc:
            self.error = str(exc) or type(exc).__name__


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Wave Desktop')
        self.setWindowIcon(QIcon(str(ROOT/'nox-icon.png')))
        self.setAcceptDrops(True)
        self.resize(1120, 704)
        self.job = self.saved = self.path = None
        self.scale = 2
        self.setStyleSheet("""
            QWidget {background:#0d1426;color:#edf2ff;font:15px Arial}
            QLabel {background:transparent}
            QLabel#headline {font:bold 39px Arial;letter-spacing:-1px;color:#fff0d9}
            QLabel#eyebrow {font:bold 13px Arial;color:#ffbe59;letter-spacing:2px}
            QLabel#intro {font:17px Arial;color:#d4defc}
            QPushButton#quiet {background:transparent;border:0;color:#b9c9ed;padding:8px}
            QPushButton#quiet:hover {color:#ffcb78}
            QLabel#brand {font:italic 900 36px Arial;letter-spacing:-2px;color:#fff0d9}
            QLabel#small {font:bold 12px Arial;letter-spacing:1px;color:#a6bae6}
            QLabel#large {font:bold 26px Arial;color:#fff0d9}
            QPushButton {border:1px solid #405383;border-radius:8px;padding:11px 13px;font:bold 14px Arial;background:#1a294c}
            QPushButton:hover {background:#2a4073;border-color:#94b1ff}
            QPushButton:focus {border:1px solid #ffdc94}
            QPushButton:checked {background:#ffbe59;color:#111a33;border-color:#ffbe59}
            QPushButton#export {background:#ffbe59;border:0;color:#101935;font:bold 16px Arial;padding:15px;border-radius:10px}
            QPushButton#export:hover {background:#ffd68a}
            QPushButton:disabled,QPushButton#export:disabled {background:#1b243b;color:#8794b7;border-color:#293550}
            QFrame#rail {background:#141f39;border:1px solid #304268;border-radius:14px}
            QSlider::groove:horizontal {height:5px;background:#46587d}
            QSlider::handle:horizontal {background:#ffbe59;width:16px;margin:-6px 0;border-radius:8px}
            QProgressBar {background:#243154;border:0;height:6px;max-height:6px;border-radius:3px}
            QProgressBar::chunk {background:#ffbe59}
        """)
        root = QVBoxLayout(self)
        root.setContentsMargins(26,18,26,18)
        root.setSpacing(16)
        def row(parent):
            layout = QHBoxLayout()
            layout.setSpacing(10)
            parent.addLayout(layout)
            return layout
        def label(parent, text, kind=''):
            w = QLabel(text)
            w.setTextFormat(Qt.PlainText)
            w.setObjectName(kind)
            parent.addWidget(w)
            return w
        def button(parent, text, slot):
            w = QPushButton(text)
            w.setCursor(Qt.PointingHandCursor)
            w.clicked.connect(slot)
            parent.addWidget(w)
            return w
        top = row(root)
        self.mark = label(top,'')
        self.mark.setPixmap(self.windowIcon().pixmap(48,48))
        label(top,'WAVE','brand')
        label(top,'  /   VIDEO STUDIO','small')
        top.addStretch()
        self.sample = button(top,'Try sample',lambda:self.load(SAMPLE))
        self.open = button(top,'+  Open file',self.choose)
        self.sample.setObjectName('quiet')
        self.home = Welcome()
        root.addWidget(self.home,1)
        welcome = QVBoxLayout(self.home)
        welcome.setContentsMargins(52,30,30,30)
        welcome.setSpacing(14)
        welcome.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        label(welcome,'WAVE    /    2×  +  4×','eyebrow')
        label(welcome,'Drop your video here','headline')
        label(welcome,'Trim, crop and upscale up to 4K.','intro')
        welcome.addSpacing(12)
        self.pick = button(welcome,'+    Choose a file',self.choose)
        self.pick.setFixedWidth(218)
        self.pick.setObjectName('export')
        label(welcome,'Video and images   ·   Local processing','small')
        self.editor = QWidget()
        root.addWidget(self.editor,1)
        middle = QHBoxLayout(self.editor)
        middle.setContentsMargins(0,0,0,0)
        middle.setSpacing(20)
        left = QVBoxLayout()
        middle.addLayout(left, 1)

        self.view = Canvas()
        left.addWidget(self.view,1)
        self.view.selected.connect(self.apply_crop)
        self.timeline = QWidget()
        timeline = QVBoxLayout(self.timeline)
        timeline.setContentsMargins(0,0,0,0)
        left.addWidget(self.timeline)
        self.seek = QSlider(Qt.Horizontal)
        self.seek.valueChanged.connect(self.scrub)
        self.seek.setTracking(False)
        timeline.addWidget(self.seek)
        cut = row(timeline)
        self.decoder = None
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)
        self.play = button(cut,'▶ Play',self.play_selection)
        self.play.setToolTip('Play selected input without audio')
        self.seek.sliderPressed.connect(self.pause)
        self.position = label(cut,'')
        cut.addStretch()
        self.mark_in = button(cut,'Set start',lambda:self.trim(True))
        self.mark_out = button(cut,'Set end',lambda:self.trim(False))
        button(cut,'Full clip',self.reset_trim)
        self.range = label(timeline,'','small')
        self.caption = label(left,'')
        self.caption.setWordWrap(True)
        rail = QFrame()
        rail.setObjectName('rail')
        rail.setFixedWidth(290)
        middle.addWidget(rail)
        panel = QVBoxLayout(rail)
        panel.setContentsMargins(18,18,18,18)
        panel.setSpacing(12)
        label(panel,'01    /    SOURCE','small')
        self.filename = label(panel,'')
        self.filename.setWordWrap(True)
        self.info = label(panel,'')
        crop_row = row(panel)
        self.crop = button(crop_row,'Crop',self.start_crop)
        self.uncrop = button(crop_row,'Reset crop',lambda:self.apply_crop(None))
        self.uncrop.setEnabled(False)
        label(panel,'02    /    UPSCALE','small')
        scales = row(panel)
        self.two = button(scales,'2×',lambda:self.set_scale(2))
        self.four = button(scales,'4×',lambda:self.set_scale(4))
        for btn in (self.two,self.four):
            btn.setCheckable(True)
        self.dimensions = label(panel,'','large')
        self.format = label(panel,'')
        self.worker_art = label(panel,'')
        self.worker_art.setAlignment(Qt.AlignCenter)
        self.worker_art.setFixedHeight(110)
        self.worker_art.hide()
        panel.addStretch()
        self.preview = button(panel,'Compare frame',self.compare)
        self.save = button(panel,'Export',self.save_as)
        self.save.setObjectName('export')
        self.reveal = button(panel,'Show in folder',lambda:QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.saved.parent))))
        self.reveal.hide()
        self.cancel = button(panel,'Cancel',self.stop)
        self.cancel.hide()
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        root.addWidget(self.bar)
        line = row(root)
        self.status = label(line,'')
        line.addStretch()
        label(line,'OFFLINE   /   CPU','small')
        self.motion = Motion(self)
        self.motion_button = button(line,'Animate Nox',self.toggle_motion)
        self.motion_button.setCheckable(True)
        self.motion_button.setChecked(QSettings('Wave','Desktop').value('animate', True, type=bool))
        self.motion.start('idle')
        button(line,'About',self.about)
        self.editor.hide()
        self.mark.hide()
        self.open.hide()
        self.bar.hide()
        self.status.setText('Your files stay on this computer.')

    def toggle_motion(self, enabled):
        QSettings('Wave','Desktop').setValue('animate', enabled)
        if self.path is None:
            self.motion.start('idle')
            if not enabled:
                self.home.art = QPixmap(str(ROOT/'nox.png'))
                self.home.update()
        elif self.job:
            self.motion.start('work')
            self.worker_art.setVisible(enabled)

    def about(self):
        QMessageBox.information(self,'About Wave Desktop',
            'Wave Desktop 1.3 · WaveSMFA-DyVSR by meylim\nBSD-3-Clause · See bundled notices.\n\n'
            'Sample: Sol Levante (2020), Netflix / Production I.G.\n'
            'Adapted, downscaled silent excerpts under CC BY 4.0.\n'
            'https://opencontent.netflix.com/\nhttps://creativecommons.org/licenses/by/4.0/')

    def choose(self):
        self.pause()
        file, _ = QFileDialog.getOpenFileName(self,'Open image or video','','Media (*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.webp *.mkv *.mp4 *.mov *.avi *.webm *.m4v);;All files (*)')
        if file:
            self.load(Path(file))

    def dragEnterEvent(self, e):
        if not self.job and e.mimeData().hasUrls() and e.mimeData().urls()[0].isLocalFile():
            e.acceptProposedAction()

    def dropEvent(self, e):
        if not self.job:
            self.load(Path(e.mimeData().urls()[0].toLocalFile()))

    def load(self, path):
        if self.job:
            return
        self.pause()
        try:
            rgb, count = inspect(path)
            rate = 1
            if not still(path):
                with av.open(str(path),options={'protocol_whitelist':'file'}) as src:
                    rate = src.streams.video[0].average_rate or 24
            self.rgb, self.count, self.rate = rgb, count, rate
        except Exception as exc:
            QMessageBox.warning(self, 'Cannot open file', str(exc))
            return
        self.motion.stop()
        self.home.hide()
        self.home.art = QPixmap()
        self.editor.show()
        self.mark.show()
        self.open.show()
        self.bar.show()
        self.box = self.saved = None
        self.path = path
        self.filename.setText(path.name if len(path.name)<30 else path.name[:15]+'…'+path.name[-12:])
        self.filename.setToolTip(str(path))
        h,w = self.rgb.shape[:2]
        self.info.setText(f'{w} × {h}  ·  '+('Image' if still(path) else 'Video'))
        self.timeline.setVisible(not still(path))
        self.seek.blockSignals(True)
        self.seek.setRange(0, max(0,self.count-1))
        self.seek.setValue(0)
        self.seek.blockSignals(False)
        self.reset_trim()
        self.apply_crop(None)
        self.status.setText('Sample loaded. Drop your own file here or choose Open file.' if path == SAMPLE else 'Ready')

    def pause(self):
        self.timer.stop()
        if self.decoder is not None:
            self.frames = None
            self.decoder.close()
            self.decoder = None
            self.play.setText('▶ Play')
            self.status.setText('Paused')

    def play_selection(self):
        if self.decoder is not None:
            self.pause()
            return
        try:
            self.decoder = av.open(str(self.path),options={'protocol_whitelist':'file'})
            stream = self.decoder.streams.video[0]
            self.base = stream.start_time or 0
            index = self.seek.value()
            if not self.start <= index < self.end-1:
                index = self.start
            self.first_pts = self.base + round(index / self.rate / stream.time_base)
            self.decoder.seek(self.first_pts,stream=stream)
            self.frames = self.decoder.decode(stream)
            self.play.setText('Pause')
            self.timer.start(max(1, round(1000/self.rate)))
            self.advance()
        except Exception as exc:
            self.pause()
            QMessageBox.warning(self,'Cannot play',str(exc))

    def advance(self):
        try:
            for frame in self.frames:
                if frame.pts is None:
                    raise ValueError('Playback requires video timestamps.')
                if frame.pts < self.first_pts:
                    continue
                i = round((frame.pts-self.base)*frame.time_base*self.rate)
                if i >= self.end:
                    break
                self.seek.blockSignals(True)
                self.seek.setValue(i)
                self.seek.blockSignals(False)
                self.rgb = frame.to_ndarray(format='rgb24')
                self.apply_crop(self.box)
                self.status.setText('Playing input  ·  muted')
                return
            self.pause()
        except Exception as exc:
            self.pause()
            QMessageBox.warning(self,'Cannot play',str(exc))

    def scrub(self):
        self.pause()
        if self.job:
            return
        try:
            with av.open(str(self.path),options={'protocol_whitelist':'file'}) as src:
                v = src.streams.video[0]
                t = (v.start_time or 0) + round(self.seek.value() / (v.average_rate or 24) / v.time_base)
                src.seek(t,stream=v)
                found = None
                for frame in src.decode(v):
                    found = frame
                    if frame.pts is None or frame.pts >= t:
                        break
                if found is not None:
                    self.rgb = found.to_ndarray(format='rgb24')
                    self.apply_crop(self.box)
        except Exception as exc:
            QMessageBox.warning(self,'Cannot seek',str(exc))

    def stamp(self, frame):
        t = round(1000*frame/self.rate)
        return f'{t//60000:02d}:{t//1000%60:02d}.{t%1000:03d}'

    def reset_trim(self):
        self.pause()
        self.start, self.end = 0, self.count
        self.show_range()

    def trim(self, left):
        self.pause()
        i = self.seek.value()
        if left:
            self.start = i
            if self.end <= i:
                self.end = self.count
        else:
            self.end = i+1
            if self.start > i:
                self.start = 0
        self.show_range()

    def show_range(self):
        self.range.setText(f'EXPORT    {self.stamp(self.start)}   —   {self.stamp(self.end)}      /      {self.end-self.start} FRAMES')
        a, b = self.start/self.count, self.end/self.count
        left = f'stop:0 #344361,stop:{a*.99999:.9f} #344361,' if a else ''
        right = f',stop:{b+(1-b)*.00001:.9f} #344361,stop:1 #344361' if b<1 else ''
        self.seek.setStyleSheet(f'QSlider::groove:horizontal {{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,{left}stop:{a:.9f} #92b3ff,stop:{b:.9f} #92b3ff{right})}}')

    def start_crop(self):
        self.pause()
        if self.view.cutting:
            self.apply_crop(self.box)
            return
        self.view.before = image(self.rgb)
        self.view.after = self.view.anchor = None
        self.view.region = QRect()
        self.view.cutting = True
        self.view.setCursor(Qt.CrossCursor)
        self.crop.setText('Cancel')
        self.caption.setText('Drag a rectangle around the area to keep. Release to apply.')
        self.view.update()

    def apply_crop(self, box):
        self.box = box
        self.set_scale(self.scale)

    def set_scale(self, scale):
        self.view.cutting = False
        self.crop.setText('Crop')
        self.uncrop.setEnabled(self.box is not None)
        self.position.setText(self.stamp(self.seek.value()))
        self.view.before = image(self.rgb,self.box)
        self.scale = scale
        self.two.setChecked(scale==2)
        self.four.setChecked(scale==4)
        self.view.after = None
        self.view.setCursor(Qt.ArrowCursor)
        self.view.update()
        self.reveal.hide()
        self.bar.setRange(0,1)
        self.bar.setValue(0)
        self.status.setText('Ready')
        h,w = cropped(self.rgb,self.box).shape[:2]
        self.dimensions.setText(f'{w*scale} × {h*scale}')
        fits = w*h*scale**2 <= 4096*2160 and max(w,h)*scale <= 8192 and min(w,h) >= 8
        self.preview.setEnabled(fits)
        self.save.setEnabled(fits)
        self.dimensions.setStyleSheet('color:#ff9e92' if not fits else '')
        if not fits:
            self.status.setText('Outside output limits. Crop the input or choose 2×.')
        self.format.setText('PNG  /  RGB' if still(self.path) else 'MKV  /  H.264 + source audio')
        self.caption.setText('Single-frame preview. Compare to see both versions.' if still(self.path) else 'Set the first and last frames to keep. Play previews the selection without sound.')
        self.save.setText('Export PNG' if still(self.path) else 'Export video')

    def compare(self):
        self.begin(None)

    def save_as(self):
        self.pause()
        suffix = '.png' if still(self.path) else '.mkv'
        base = Path.home() if self.path == SAMPLE else self.path.parent
        name = base / f'{self.path.stem}-wave-{self.scale}x{suffix}'
        file, _ = QFileDialog.getSaveFileName(self,'Choose a new file',str(name),'Wave output (*'+suffix+')',options=QFileDialog.DontConfirmOverwrite)
        if file:
            target = Path(file)
            if target.suffix.lower()!=suffix:
                target = Path(str(target)+suffix)
            self.begin(target)

    def busy(self, value):
        self.motion.start('work' if value else None)
        self.worker_art.setVisible(value and self.motion.mode is not None)
        for widget in (self.open,self.sample,self.timeline,self.crop,self.uncrop,self.two,self.four,self.preview,self.save):
            widget.setEnabled(not value)
        self.uncrop.setEnabled(not value and self.box is not None)
        self.preview.setVisible(not value)
        self.save.setVisible(not value)
        self.cancel.setVisible(value)
        self.cancel.setEnabled(value)
        self.reveal.hide()

    def begin(self, target):
        self.pause()
        if self.job:
            return
        if self.view.cutting:
            self.apply_crop(self.box)
        self.busy(True)
        self.status.setText('Rendering frame…' if target is None else 'Starting export…')
        self.bar.setRange(0,0)
        edits = dict(box=self.box, start=self.start, end=self.end if self.end < self.count else None)
        self.job = Job(self.path,self.scale,cropped(self.rgb,self.box),target,edits)
        self.job.progress.connect(self.progress)
        self.job.finished.connect(self.finished)
        self.job.start()

    def progress(self,n):
        if self.job and not self.job.isInterruptionRequested():
            self.bar.setRange(0,max(n,self.end-self.start))
            self.bar.setValue(n)
            self.status.setText(f'Exporting  ·  frame {n} of ~{max(n,self.end-self.start)}')

    def stop(self):
        self.job.requestInterruption()
        self.cancel.setEnabled(False)
        self.status.setText('Stopping after the current frame…')

    def finished(self):
        job, self.job = self.job, None
        job.deleteLater()
        self.busy(False)
        self.bar.setRange(0,1)
        self.bar.setValue(0)
        if job.error:
            self.status.setText('Could not complete the operation.')
            QMessageBox.warning(self,'Wave',job.error)
        elif job.cancelled and not (job.target and job.target.exists()):
            self.status.setText('Cancelled')
        elif job.target is None:
            if job.result is None:
                return
            self.view.after = image(job.result)
            self.view.fraction = .50
            self.view.setCursor(Qt.SplitHCursor)
            self.view.update()
            self.caption.setText('Drag the divider to compare input and Wave. Video export also uses previous frames.')
            self.status.setText('Preview ready')
        else:
            self.saved = job.target
            self.reveal.show()
            self.status.setText('Export complete')
        if self.saved == job.target and self.saved is not None and self.saved.exists():
            self.bar.setValue(1)

    def closeEvent(self, e):
        self.pause()
        if self.job:
            self.stop()
            e.ignore()
        else:
            self.motion.stop()
            e.accept()


def main():
    test = '--self-test' in sys.argv
    if test:
        os.environ['QT_QPA_PLATFORM'] = 'offscreen'
    app = QApplication(sys.argv)
    if test:
        def fail(parent, title, message):
            raise RuntimeError(message)
        QMessageBox.warning = fail
    win = Window()
    if test:
        from checks import run
        run(win, app)
        return 0
    win.show()
    return app.exec()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        if '--self-test' not in sys.argv:
            raise
        import traceback
        Path('test-error.txt').write_text(traceback.format_exc(), encoding='utf8')
        sys.exit(1)
