"""Run in a no-network non-root container. Only aggregate counts leave the sandbox."""
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys

src, out = Path("/src"), Path("/out")
wrap = ("malloc", "calloc", "realloc", "aligned_alloc", "free",
        "memcpy", "memmove", "memcmp", "strcmp", "strncmp", "memchr", "strlen", "strnlen")
gcc = ["/usr/bin/gcc-14", "-O2", "-std=gnu17", "-fno-use-linker-plugin", "-I", src, "-I", out]
nobuiltin = [f"-fno-builtin-{name}" for name in wrap]

def call(command, tag, limit=180):
    p = subprocess.run(command, capture_output=True, text=True, timeout=limit, cwd=out)
    if p.returncode:
        (out / f"diagnostic-{tag}").write_text(p.stdout+p.stderr)
        raise RuntimeError(f"{tag} stopped, exit {p.returncode}")
    return p.stdout

def cases():
    spec = importlib.util.spec_from_file_location("fixed_card", src / "model.py")
    model = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = model
    spec.loader.exec_module(model)
    original = list(model.large(0))
    assert original and original == list(model.large(0))
    targets = json.loads((src / "selected.json").read_text()).get("targets", [])
    accepted = [entry for entry in original if not targets or entry[0] in targets]
    assert accepted
    _, small, large = accepted[0]
    for label, data in (("small",small),("large",large)):
        code, result = model.run(0, data, 1 << 28)
        (out / label).write_bytes(struct.pack("=3Q", len(data), len(result), code) + data + result)
    return len(large)/len(small)

def measure(arm, source):
    obj, driver = out / f"{arm}.o", out / f"count-{arm}"
    call([*gcc, *nobuiltin, "-fno-inline", "-finstrument-functions", "-c", source, "-o", obj], f"object-{arm}")
    call([*gcc, *nobuiltin, "/ops.c", obj, *[f"-Wl,--wrap={name}" for name in wrap], "-o", driver], f"driver-{arm}")
    return {size: json.loads(call([driver, out / size], f"run-{arm}-{size}")) for size in ("small","large")}

ratio = cases()
call(["/compiler/newlangc", "--errors=some", "--contracts=check", "--emit-c-library", out / "port", src / "port.nl"], "pank")
result = {"inputs_verified_both": 2, "input_growth": round(ratio, 2),
          "pank": measure("pank", out / "port.c"), "c": measure("c", src / "unit.c")}
(out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
print("Both arms equal expected outputs on two fixed sizes; operation counters saved.")
