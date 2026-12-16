from pathlib import Path
from hashlib import sha256
import subprocess
import sys

root=Path(sys.argv[1]).resolve() / "previous-draft"
compiler=Path("../build/newlangc").resolve()
cases=[
    ("r05", 0, 0, None), ("r06", 3, 3, "NUMERIC-CONVERSION-RANGE"),
    ("ordinary-helper", 0, 0, None), ("assert-marker", 0, 0, None),
    ("ordinary-equal-u8", 0, 0, None), ("widened-other-u8", 0, 4, "V1-BACKEND-UNSUPPORTED"),
]

def invoke(base, label, expected, *args):
    call=tuple(map(str, args))
    proc=subprocess.run(call, capture_output=True)
    for postfix, data in (("stdout", proc.stdout), ("stderr", proc.stderr),
                          ("status", f"{proc.returncode}\n".encode()),
                          ("command", ("\n".join(call) + "\n").encode())):
        (base.parent / f"{base.name}.{label}.{postfix}").write_bytes(data)
    assert proc.returncode == expected, (call, proc.returncode, proc.stderr)
    return proc

for name, check, emit, diagnostic in cases:
    base=root / name
    source=base.with_suffix(".pank")
    result=invoke(base, "check", check, compiler, "--check", source)
    assert not result.stdout and (not result.stderr or diagnostic.encode() in result.stderr)
    result=invoke(base, "emit", emit, compiler, source)
    named=base.with_suffix(".c")
    missing=root / (name + ".missing.c")
    missing.unlink(missing_ok=True)
    sentinel=b"/* preserved output */\n"
    named.write_bytes(sentinel)
    before=named.stat()
    for output in (named, missing):
        replay=invoke(base, output.name, emit, compiler, "--emit-c17-to", output, source)
        assert not replay.stdout
        if emit:
            assert diagnostic.encode() in replay.stderr
        else:
            assert not replay.stderr and output.read_bytes()==result.stdout
    if emit:
        assert not result.stdout and diagnostic.encode() in result.stderr
        after=named.stat()
        assert named.read_bytes()==sentinel and not missing.exists()
        assert (before.st_ino, before.st_mtime_ns, before.st_ctime_ns) == (
            after.st_ino, after.st_mtime_ns, after.st_ctime_ns)
    else:
        assert not result.stderr and result.stdout
        for opt in ("-O0", "-O2"):
            exe=root / (name + opt)
            invoke(base, opt + ".build", 0, "/usr/bin/gcc", opt, "-std=c17",
                   "-pedantic-errors", "-Werror", "-Wall", "-Wextra", named, "-o", exe)
            native=invoke(base, opt + ".run", 0, exe)
            assert not native.stdout and not native.stderr
            exe.unlink()
    print(name, sha256(source.read_bytes()).hexdigest(), check, emit, len(result.stdout),
          "named-output-preserved" if emit else "strict-C17-native-O0-O2", sep="\t", flush=True)
