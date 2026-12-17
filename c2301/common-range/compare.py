from pathlib import Path
import os
import subprocess
import sys

compiler, files, out, build = map(Path, sys.argv[1:])
sentinel = b"int old_preserved;\n"
rows = []
def invoke(output, label, args):
    result = subprocess.run(args, capture_output=True, check=False, timeout=60)
    (output / (label + ".stdout")).write_bytes(result.stdout)
    (output / (label + ".stderr")).write_bytes(result.stderr)
    (output / (label + ".status")).write_text(str(result.returncode) + "\n")
    return result
for path in sorted(files.glob("*.pank")):
    evidence = out / path.stem
    evidence.mkdir()
    chk = invoke(evidence, "check", [compiler, "--check", path])
    emit = invoke(evidence, "emit", [compiler, path])
    native = []
    if emit.returncode != 0:
        assert emit.stdout == b""
        old = evidence / "old.c"
        absent = evidence / "absent.c"
        old.write_bytes(sentinel)
        before = old.stat()
        for label, dest in (("named", old), ("absent", absent)):
            test = invoke(evidence, label, [compiler, "--emit-c17-to", dest, path])
            assert test.returncode == emit.returncode and not test.stdout
        assert old.read_bytes() == sentinel and not absent.exists()
        after = old.stat()
        assert (before.st_ino, before.st_mtime_ns, before.st_ctime_ns) == (
            after.st_ino, after.st_mtime_ns, after.st_ctime_ns)
        native.append("no-clobber")
    else:
        generated = evidence / "generated.c"
        generated.write_bytes(emit.stdout)
        for optimization in ("0", "2"):
            binary = build / f"probe-{path.stem}-{optimization}"
            bundle = invoke(evidence, "cc-O"+optimization,
                ["cc", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror",
                 "-O"+optimization, generated, "-o", binary])
            native.append(f"cc{optimization}={bundle.returncode}")
            if bundle.returncode == 0:
                execute = invoke(evidence,"native-O"+optimization,[binary])
                native.append(f"native{optimization}={execute.returncode}")
    rows.append((path.stem, str(chk.returncode), str(emit.returncode), " ".join(native),
        chk.stderr.decode().strip().replace("\n", " "),
        emit.stderr.decode().strip().replace("\n", " ")))
for row in rows:
    print("\t".join(row))
