"""Only ship the adapter, documentation, license and generated package metadata."""
from pathlib import Path
import tarfile
import zipfile

root = Path("dist")
version = "0.2.1"
base = f"wave_sr_local-{version}"
wheel = root / f"{base}-py3-none-any.whl"
source = root / f"{base}.tar.gz"
code = {"wave_sr_local/" + name for name in ("__init__.py", "runtime.py", "vs.py")}
metadata = {f"{base}.dist-info/" + name for name in ("METADATA", "WHEEL", "RECORD", "top_level.txt", "licenses/LICENSE")}
info = {"wave_sr_local.egg-info/" + name for name in ("PKG-INFO", "SOURCES.txt", "dependency_links.txt", "requires.txt", "top_level.txt")}
docs = {"README.md", "LICENSE", "pyproject.toml"}

def check(actual, expected):
    if set(actual) != expected or len(actual) != len(expected):
        raise SystemExit(f"Unexpected distribution contents: {set(actual) ^ expected} or duplicate entries")

check(list(root.iterdir()), {wheel, source})
with zipfile.ZipFile(wheel) as z, tarfile.open(source) as tar:
    check(z.namelist(), code | metadata)
    files = [m for m in tar if not m.isdir()]
    if not all(m.isfile() for m in files):
        raise SystemExit("Unexpected archive link")
    check([m.name for m in files], {f"{base}/{name}" for name in code | docs | info | {"PKG-INFO", "setup.cfg"}})
    for name in code | docs:
        expected = Path(name).read_bytes().replace(b"\r\n", b"\n")
        if tar.extractfile(f"{base}/{name}").read().replace(b"\r\n", b"\n") != expected:
            raise SystemExit(name)
        if name in code and z.read(name).replace(b"\r\n", b"\n") != expected:
            raise SystemExit(name)
print("Distribution contents verified")
