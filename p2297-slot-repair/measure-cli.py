import hashlib
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parent
name = sys.argv[1]
compiler = Path(sys.argv[2]).resolve()
output = root / "comparisons" / name
output.mkdir(parents=True, exist_ok=False)
print("source\tcheck\tc17\tdiagnostic\tbytes\tnamed\tmissing\tdefinition_site")
inputs = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else root / "cases"
for source in sorted(inputs.glob("*.pank")):
    case = output / source.stem
    case.mkdir()

    def run(label, *args):
        command = (str(compiler), *map(str, args), str(source))
        result = subprocess.run(command, capture_output=True)
        (case / (label + ".command")).write_text("\n".join(command) + "\n")
        (case / (label + ".status")).write_text(str(result.returncode) + "\n")
        (case / (label + ".stdout")).write_bytes(result.stdout)
        (case / (label + ".stderr")).write_bytes(result.stderr)
        return result

    def identity(path):
        if not path.exists():
            return None
        info = path.stat()
        return (info.st_mode, info.st_ino, info.st_size, info.st_mtime_ns,
                hashlib.sha256(path.read_bytes()).hexdigest())

    checked = run("check", "--check")
    emitted = run("default")
    named = case / "named.c"
    missing = case / "missing.c"
    named.write_bytes(b"/* Existing output from the previous compile. */\n")
    before = identity(named)
    written = run("named", "--emit-c17-to", named)
    created = run("missing", "--emit-c17-to", missing)
    assert not checked.stdout and not written.stdout and not created.stdout
    assert written.returncode == created.returncode == emitted.returncode
    if emitted.returncode:
        assert emitted.stdout == b"" and identity(named) == before and not missing.exists()
    else:
        assert named.read_bytes() == missing.read_bytes() == emitted.stdout
    diagnostic = re.search(rb"\[([A-Z0-9-]+)\]", checked.stderr or emitted.stderr)
    location = re.search(rb":(\d+:\d+)[-:]", checked.stderr or emitted.stderr)
    print(source.stem, checked.returncode, emitted.returncode,
          diagnostic[1].decode() if diagnostic else "-", len(emitted.stdout),
          "saved" if emitted.returncode else "written",
          "absent" if emitted.returncode else "created",
          location[1].decode() if location else "-", sep="\t", flush=True)
