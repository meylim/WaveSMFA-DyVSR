"""Run from desktop/ on the target operating system."""
from importlib.metadata import distributions
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from PIL import Image

mac = sys.platform == 'darwin'
windows = sys.platform == 'win32'
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtGui import QImage, QPainter
canvas = QImage(512,512,QImage.Format_ARGB32_Premultiplied)
canvas.fill(0)
painter = QPainter(canvas)
QSvgRenderer('pip.svg').render(painter)
painter.end()
canvas.save('icon.png')
icon = Image.open('icon.png')
args = [sys.executable,'-m','PyInstaller','--clean','--noconfirm','--windowed',
        '--name','Wave','--onedir','--collect-all','av','--collect-binaries','onnxruntime']
if mac or windows:
    file = 'icon.icns' if mac else 'icon.ico'
    icon.save(file)
    args.extend(['--icon',file])
for file in ['wave2.onnx','wave4.onnx','Sol-Levante.mp4','pip.svg','NOTICES.txt','../LICENSE']:
    args.extend(['--add-data',file+':.'])
subprocess.run(args+['app.py'],check=True)
dist = Path('dist')
bundle = dist/('Wave.app' if mac else 'Wave')
exe = bundle/('Contents/MacOS/Wave' if mac else 'Wave.exe' if windows else 'Wave')
try:
    subprocess.run([str(exe.resolve()),'--self-test'],check=True,timeout=150)
except subprocess.CalledProcessError:
    if Path('test-error.txt').exists():
        print(Path('test-error.txt').read_text(encoding='utf8'))
    raise

stage = Path('build/package')
stage.mkdir(exist_ok=True)
for file in ['../LICENSE','NOTICES.txt','README.md']:
    shutil.copy(file,stage)
for pkg in distributions():
    for item in pkg.files or []:
        if item.name.upper().startswith(('LICENSE','COPYING','NOTICE','THIRDPARTYNOTICE')) or 'licenses' in item.parts:
            if '..' in item.parts or not item.locate().is_file():
                continue
            path = stage/'licenses'/item
            path.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy(item.locate(),path)
for name in ['LGPL-3.0','GPL-3.0','GPL-2.0']:
    shutil.copy(name+'.txt',stage/'licenses')
if mac:
    subprocess.run(['ditto',str(bundle),str(stage/bundle.name)],check=True)
    chip = 'AppleSilicon' if platform.machine() == 'arm64' else 'Intel'
    subprocess.run(['ditto','-c','-k','--sequesterRsrc',str(stage),str(dist/f'Wave-macOS-{chip}.zip')],check=True)
else:
    shutil.copytree(bundle,stage/'Wave',symlinks=True,dirs_exist_ok=True)
    name = 'Wave-Windows-x64' if windows else 'Wave-Linux-x64'
    shutil.make_archive(str(dist/name),'zip' if windows else 'gztar',stage)
