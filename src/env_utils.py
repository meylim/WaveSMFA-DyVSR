import os
import sys
import json
import site
from pathlib import Path


def setup_windows_cuda_dlls() -> list[str]:
    """Ensure torch, tensorrt, and nvidia CUDA DLL directories are visible on Windows."""
    added = []
    if sys.platform != "win32":
        return added

    candidate_roots = []
    try:
        candidate_roots.extend(site.getsitepackages())
    except Exception:
        pass
    try:
        usp = site.getusersitepackages()
        if usp:
            candidate_roots.append(usp)
    except Exception:
        pass

    seen = set()
    rel_dirs = [
        Path("torch") / "lib",
        Path("tensorrt_libs"),
        Path("tensorrt_cu12_libs"),
        Path("nvidia") / "cuda_runtime" / "bin",
        Path("nvidia") / "cudnn" / "bin",
        Path("nvidia") / "cublas" / "bin",
        Path("nvidia") / "cufft" / "bin",
        Path("nvidia") / "cusparse" / "bin",
        Path("nvidia") / "cusolver" / "bin",
        Path("nvidia") / "cuda_nvrtc" / "bin",
    ]
    path_entries = os.environ.get("PATH", "").split(os.pathsep)

    for root in candidate_roots:
        rpath = Path(root)
        if not rpath.exists():
            continue
        for rel in rel_dirs:
            d = rpath / rel
            if d.is_dir():
                ds = str(d.resolve())
                if ds not in seen:
                    seen.add(ds)
                    try:
                        os.add_dll_directory(ds)
                    except Exception:
                        pass
                    if ds not in path_entries:
                        path_entries.insert(0, ds)
                    added.append(ds)

    os.environ["PATH"] = os.pathsep.join(path_entries)

    return added
