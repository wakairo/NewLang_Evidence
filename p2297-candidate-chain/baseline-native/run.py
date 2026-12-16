from pathlib import Path
from shutil import which
import runpy

out = Path(__file__).resolve().parent
native = runpy.run_path("tests/p2234/run.py")["native"]
cases = {
    "old": ("c-stronger-demand", "c-local-assertion", "entry-first-proof-preserved"),
    "main": ("c-local-assertion",),
}
for source, order in cases.items():
    for case in order:
        data = (out.parent / "comparisons" / source / case / "default.stdout").read_bytes()
        assert data
        for host_name in ("gcc", "clang"):
            folder = out / f"{source}-{case}-{host_name}"
            folder.mkdir()
            native(folder, case, which(host_name), "none", "saved-C", data, b"")
            print(source, case, host_name, "strict C17 O0/O2 and native pass", flush=True)
