"""Wave Desktop — standalone local inference."""
import os
import sys
from pathlib import Path
from PySide6.QtCore import Qt, QThread, Signal, QRect, QUrl
from PySide6.QtGui import QPainter, QImage, QColor, QFont, QDesktopServices, QIcon
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QPushButton, QFrame,
    QVBoxLayout, QHBoxLayout, QFileDialog, QProgressBar, QMessageBox, QSlider)
from engine import Wave, ROOT, SAMPLE, inspect, still, export, av

INK = '#291b2b'
RED = '#ff5834'
PAPER = '#ffefd4'
GOLD = '#ffbc35'


def image(rgb):
    h, w = rgb.shape[:2]
    return QImage(rgb.data, w, h, rgb.strides[0], QImage.Format_RGB888).copy()


class Canvas(QWidget):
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
        p.drawImage(r, self.before)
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

    def mousePressEvent(self, e):
        if self.after is not None:
            width = self.before.size().scaled(self.size(), Qt.KeepAspectRatio).width()
            self.fraction = min(1., max(0., .5+(e.position().x()-self.width()/2)/width))
            self.update()

    mouseMoveEvent = mousePressEvent


class Job(QThread):
    progress = Signal(int)

    def __init__(self, path, scale, rgb, target):
        super().__init__()
        self.path, self.scale, self.rgb, self.target = path, scale, rgb, target
        self.error = self.result = None
        self.cancelled = False

    def run(self):
        try:
            if self.target is None:
                self.result = Wave(self.scale)(self.rgb)
            else:
                export(self.path, self.target, self.scale, self.progress.emit,
                       self.isInterruptionRequested)
            self.cancelled = self.isInterruptionRequested()
        except Exception as exc:
            self.error = str(exc) or type(exc).__name__


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Wave Desktop')
        self.setWindowIcon(QIcon(str(ROOT/'icon.png')))
        self.setAcceptDrops(True)
        self.resize(1120, 704)
        self.job = self.saved = self.path = None
        self.scale = 2
        self.setStyleSheet("""
            QWidget {background:#fff0d6;color:#291b2b;font:15px Arial}
            QLabel#brand {font:italic 900 39px Arial;letter-spacing:-2px;color:#ff5834}
            QLabel#small {font:bold 12px Arial;letter-spacing:1px;color:#704d4c}
            QLabel#large {font:bold 24px Arial}
            QPushButton {border:2px solid #291b2b;padding:10px 12px;font:bold 14px Arial;background:#fff9ed}
            QPushButton:hover {background:#ffd878}
            QPushButton:checked {background:#ffbc35}
            QPushButton#export {background:#ff5834;color:#221321;font:bold 16px Arial;padding:14px}
            QPushButton#export:hover {background:#ff8051}
            QPushButton:disabled {background:#e2d5bf;color:#756358}
            QFrame#rail {border:2px solid #291b2b}
            QSlider::groove:horizontal {height:5px;background:#291b2b}
            QSlider::handle:horizontal {background:#ff5834;width:14px;margin:-6px 0}
            QProgressBar {background:#e8d8bc;border:0;height:6px;max-height:6px}
            QProgressBar::chunk {background:#f14526}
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
        label(top,'WAVE','brand')
        label(top,'  /   DESKTOP     01','small')
        top.addStretch()
        self.sample = button(top,'Try sample',lambda:self.load(SAMPLE))
        self.open = button(top,'+  Open file',self.choose)
        middle = row(root)
        middle.setSpacing(20)
        left = QVBoxLayout()
        middle.addLayout(left, 1)
        root.setStretch(1,1)
        self.view = Canvas()
        left.addWidget(self.view,1)
        self.seek = QSlider(Qt.Horizontal)
        self.seek.valueChanged.connect(self.scrub)
        self.seek.setTracking(False)
        left.addWidget(self.seek)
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
        panel.addSpacing(8)
        label(panel,'02    /    UPSCALE','small')
        scales = row(panel)
        self.two = button(scales,'2×',lambda:self.set_scale(2))
        self.four = button(scales,'4×',lambda:self.set_scale(4))
        for btn in (self.two,self.four):
            btn.setCheckable(True)
        self.dimensions = label(panel,'','large')
        self.format = label(panel,'')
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
        button(line,'About',self.about)
        self.load(SAMPLE)

    def about(self):
        QMessageBox.information(self,'About Wave Desktop',
            'Wave Desktop 1.0 · WaveSMFA-DyVSR by meylim\nBSD-3-Clause · See bundled notices.\n\n'
            'Sample: Sol Levante (2020), Netflix / Production I.G.\n'
            'Adapted, downscaled silent excerpts under CC BY 4.0.\n'
            'https://opencontent.netflix.com/\nhttps://creativecommons.org/licenses/by/4.0/')

    def choose(self):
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
        try:
            self.rgb, self.count = inspect(path)
        except Exception as exc:
            QMessageBox.warning(self, 'Cannot open file', str(exc))
            return
        self.saved = None
        self.path = path
        self.filename.setText(path.name if len(path.name)<30 else path.name[:15]+'…'+path.name[-12:])
        self.filename.setToolTip(str(path))
        h,w = self.rgb.shape[:2]
        self.info.setText(f'{w} × {h}  ·  '+('Image' if still(path) else 'Video'))
        self.seek.setVisible(not still(path))
        self.seek.blockSignals(True)
        self.seek.setRange(0, max(0,self.count-1))
        self.seek.setValue(6 if path == SAMPLE else 0)
        self.seek.blockSignals(False)
        self.view.before = image(self.rgb)
        self.set_scale(self.scale)
        self.status.setText('Sample loaded. Drop your own file here or choose Open file.' if path == SAMPLE else 'Ready')

    def scrub(self):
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
                    self.view.before = image(self.rgb)
                    self.set_scale(self.scale)
        except Exception as exc:
            QMessageBox.warning(self,'Cannot seek',str(exc))

    def set_scale(self, scale):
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
        h,w = self.rgb.shape[:2]
        self.dimensions.setText(f'{w*scale} × {h*scale}')
        self.format.setText('PNG  /  RGB' if still(self.path) else 'MKV  /  H.264 + source audio')
        self.caption.setText('Single-frame preview. Compare to see both versions.' if still(self.path) else 'Choose a frame above. Export processes the entire video.')
        self.save.setText('Export PNG' if still(self.path) else 'Export video')

    def compare(self):
        self.begin(None)

    def save_as(self):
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
        for widget in (self.open,self.sample,self.seek,self.two,self.four,self.preview,self.save):
            widget.setEnabled(not value)
        self.cancel.setVisible(value)
        self.cancel.setEnabled(value)
        self.reveal.hide()

    def begin(self, target):
        if self.job:
            return
        self.busy(True)
        self.status.setText('Rendering frame…' if target is None else 'Starting export…')
        self.bar.setRange(0,0)
        self.job = Job(self.path,self.scale,self.rgb,target)
        self.job.progress.connect(self.progress)
        self.job.finished.connect(self.finished)
        self.job.start()

    def progress(self,n):
        if self.job and not self.job.isInterruptionRequested():
            self.bar.setRange(0,max(n,self.count))
            self.bar.setValue(n)
            self.status.setText(f'Exporting  ·  frame {n} of ~{max(n,self.count)}')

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
        if self.job:
            self.stop()
            e.ignore()
        else:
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
