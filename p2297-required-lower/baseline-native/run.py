from pathlib import Path
from shutil import which
import runpy

out = Path(__file__).resolve().parent
native = runpy.run_path("tests/p2234/run.py")["native"]
for label, case in (
    ("old", "tighter-initial"), ("old", "local-assertion"),
    ("old-initial-bound-controls", "stronger-preserves-dead-edge"),
    ("main", "local-assertion"),
):
    data = (out.parent / "comparisons" / label / case / "default.stdout").read_bytes()
    assert data
    for host_name in ("gcc", "clang"):
        host = which(host_name)
        folder = out / f"{label}-{case}-{host_name}"
        folder.mkdir()
        native(folder, case, host, "none", "saved-C", data, b"")
        print(label, case, host_name, "strict C17 O0/O2 and native pass")
